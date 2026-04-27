from __future__ import annotations

from app.models.audit_event import AuditEvent
from app.models.comment import Comment
from app.models.project import Project
from app.models.task import Task
from app.models.user import User
from app.schemas.audit import AuditEventResponse
from app.schemas.comment import CommentResponse
from app.schemas.project import ProjectResponse
from app.schemas.task import TaskResponse
from app.schemas.user import UserSummary


def user_summary(user: User) -> UserSummary:
    return UserSummary.model_validate(user)


def comment_response(comment: Comment) -> CommentResponse:
    return CommentResponse(
        id=comment.id,
        body=comment.body,
        created_at=comment.created_at,
        author=user_summary(comment.author),
    )


def task_response(task: Task) -> TaskResponse:
    return TaskResponse(
        id=task.id,
        title=task.title,
        description=task.description,
        status=task.status,
        priority=task.priority,
        project_id=task.project_id,
        created_at=task.created_at,
        updated_at=task.updated_at,
        creator=user_summary(task.creator),
        assignee=user_summary(task.assignee) if task.assignee else None,
        comments=[comment_response(comment) for comment in task.comments],
    )


def project_response(project: Project) -> ProjectResponse:
    open_task_total = sum(1 for task in project.tasks if task.status != "done")
    return ProjectResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        created_at=project.created_at,
        updated_at=project.updated_at,
        owner=user_summary(project.owner),
        task_total=len(project.tasks),
        open_task_total=open_task_total,
    )


def audit_event_response(event: AuditEvent) -> AuditEventResponse:
    return AuditEventResponse(
        id=event.id,
        event_type=event.event_type,
        entity_type=event.entity_type,
        entity_id=event.entity_id,
        details=event.details,
        created_at=event.created_at,
        actor=user_summary(event.actor) if event.actor else None,
    )

