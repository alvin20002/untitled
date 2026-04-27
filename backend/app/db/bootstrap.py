from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import engine
from app.models.audit_event import AuditEvent
from app.models.comment import Comment
from app.models.project import Project
from app.models.task import Task
from app.models.user import User


def create_schema() -> None:
    Base.metadata.create_all(bind=engine)


def seed_demo_data(db: Session) -> None:
    existing_users = db.scalar(select(func.count(User.id)))
    if existing_users:
        return

    admin = User(
        full_name="Amina Kovac",
        email="admin@flowforge.local",
        password_hash=hash_password("Admin123!"),
        role="admin",
    )
    member = User(
        full_name="Leo Martins",
        email="member@flowforge.local",
        password_hash=hash_password("Member123!"),
        role="member",
    )
    db.add_all([admin, member])
    db.flush()

    project = Project(
        name="Student Portal Redesign",
        description="Coordinate design, delivery, and QA work for the student portal refresh.",
        owner_id=admin.id,
    )
    db.add(project)
    db.flush()

    task_1 = Task(
        title="Draft backlog for MVP release",
        description="Capture the first release backlog with owners, priorities, and acceptance criteria.",
        status="in_progress",
        priority="high",
        project_id=project.id,
        creator_id=admin.id,
        assignee_id=member.id,
    )
    task_2 = Task(
        title="QA smoke checklist",
        description="Create the smoke test checklist that will be used during the demo and rollout.",
        status="todo",
        priority="medium",
        project_id=project.id,
        creator_id=admin.id,
        assignee_id=admin.id,
    )
    db.add_all([task_1, task_2])
    db.flush()

    comment = Comment(
        body="Initial kickoff is complete. Next step is validating the backlog with stakeholders.",
        task_id=task_1.id,
        author_id=admin.id,
    )
    db.add(comment)
    db.add_all(
        [
            AuditEvent(
                event_type="seed.created",
                entity_type="project",
                entity_id=project.id,
                actor_id=admin.id,
                details={"message": "Seed data bootstrapped for demo."},
            ),
            AuditEvent(
                event_type="task.created",
                entity_type="task",
                entity_id=task_1.id,
                actor_id=admin.id,
                details={"title": task_1.title},
            ),
        ]
    )
    db.commit()

