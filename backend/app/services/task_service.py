from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.cache import dashboard_cache
from app.core.errors import AppError
from app.models.comment import Comment
from app.models.project import Project
from app.models.task import Task
from app.models.user import User
from app.repositories.comment_repository import CommentRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository
from app.schemas.comment import CommentCreateRequest, CommentResponse
from app.schemas.task import TaskCreateRequest, TaskResponse, TaskUpdateRequest
from app.services.audit_service import record_event
from app.services.presenters import comment_response, task_response


class TaskService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.projects = ProjectRepository(db)
        self.tasks = TaskRepository(db)
        self.comments = CommentRepository(db)
        self.users = UserRepository(db)

    def list_tasks(self, project_id: int | None = None, status: str | None = None) -> list[TaskResponse]:
        return [task_response(task) for task in self.tasks.list_tasks(project_id=project_id, status=status)]

    def create_task(self, current_user: User, payload: TaskCreateRequest) -> TaskResponse:
        project = self._get_project_or_404(payload.project_id)
        assignee = self._get_assignee(payload.assignee_id)
        task = Task(
            title=payload.title.strip(),
            description=payload.description.strip(),
            status="todo",
            priority=payload.priority,
            project_id=project.id,
            creator_id=current_user.id,
            assignee_id=assignee.id if assignee else None,
        )
        self.tasks.create(task)
        self.db.flush()
        record_event(
            self.db,
            actor_id=current_user.id,
            event_type="task.created",
            entity_type="task",
            entity_id=task.id,
            details={"title": task.title, "project_id": project.id},
        )
        self.db.commit()
        self.db.refresh(task)
        task = self._get_task_or_404(task.id)
        self._invalidate_cache()
        return task_response(task)

    def update_task(self, current_user: User, task_id: int, payload: TaskUpdateRequest) -> TaskResponse:
        task = self._get_task_or_404(task_id)
        self._ensure_can_manage_task(current_user, task)
        assignee = self._get_assignee(payload.assignee_id)
        task.title = payload.title.strip()
        task.description = payload.description.strip()
        task.status = payload.status
        task.priority = payload.priority
        task.assignee_id = assignee.id if assignee else None
        record_event(
            self.db,
            actor_id=current_user.id,
            event_type="task.updated",
            entity_type="task",
            entity_id=task.id,
            details={"status": task.status, "priority": task.priority},
        )
        self.db.commit()
        self.db.refresh(task)
        task = self._get_task_or_404(task.id)
        self._invalidate_cache()
        return task_response(task)

    def delete_task(self, current_user: User, task_id: int) -> dict[str, str]:
        task = self._get_task_or_404(task_id)
        self._ensure_can_manage_task(current_user, task)
        record_event(
            self.db,
            actor_id=current_user.id,
            event_type="task.deleted",
            entity_type="task",
            entity_id=task.id,
            details={"title": task.title},
        )
        self.tasks.delete(task)
        self.db.commit()
        self._invalidate_cache()
        return {"status": "deleted"}

    def add_comment(self, current_user: User, task_id: int, payload: CommentCreateRequest) -> CommentResponse:
        task = self._get_task_or_404(task_id)
        comment = Comment(body=payload.body.strip(), task_id=task.id, author_id=current_user.id)
        self.comments.create(comment)
        self.db.flush()
        record_event(
            self.db,
            actor_id=current_user.id,
            event_type="comment.created",
            entity_type="comment",
            entity_id=comment.id,
            details={"task_id": task.id},
        )
        self.db.commit()
        self.db.refresh(comment)
        comment = self.comments.get_by_id(comment.id)
        self._invalidate_cache()
        return comment_response(comment)

    def delete_comment(self, current_user: User, comment_id: int) -> dict[str, str]:
        comment = self.comments.get_by_id(comment_id)
        if comment is None:
            raise AppError("Comment was not found.", 404, "comment_not_found")
        if current_user.role != "admin" and comment.author_id != current_user.id:
            raise AppError("You do not have permission to delete this comment.", 403, "forbidden")
        record_event(
            self.db,
            actor_id=current_user.id,
            event_type="comment.deleted",
            entity_type="comment",
            entity_id=comment.id,
            details={"task_id": comment.task_id},
        )
        self.comments.delete(comment)
        self.db.commit()
        self._invalidate_cache()
        return {"status": "deleted"}

    def _get_task_or_404(self, task_id: int) -> Task:
        task = self.tasks.get_by_id(task_id)
        if task is None:
            raise AppError("Task was not found.", 404, "task_not_found")
        return task

    def _get_project_or_404(self, project_id: int) -> Project:
        project = self.projects.get_by_id(project_id)
        if project is None:
            raise AppError("Project was not found.", 404, "project_not_found")
        return project

    def _get_assignee(self, assignee_id: int | None) -> User | None:
        if assignee_id is None:
            return None
        assignee = self.users.get_by_id(assignee_id)
        if assignee is None:
            raise AppError("Assignee was not found.", 404, "assignee_not_found")
        return assignee

    @staticmethod
    def _ensure_can_manage_task(current_user: User, task: Task) -> None:
        project_owner_id = task.project.owner_id
        if current_user.role == "admin":
            return
        if task.creator_id == current_user.id or task.assignee_id == current_user.id or project_owner_id == current_user.id:
            return
        raise AppError("You do not have permission to modify this task.", 403, "forbidden")

    @staticmethod
    def _invalidate_cache() -> None:
        dashboard_cache.invalidate_prefix("dashboard:")
