"""
Capa CRUD con toda la lógica de acceso a datos.
Incluye comprobación de ownership y paginación eficiente.
"""
from __future__ import annotations

import uuid
from typing import Optional, Tuple

from sqlalchemy import select, func, update, delete
from sqlalchemy.orm import Session

from app import schemas
from app.auth import get_password_hash, verify_password
from app.models import User, Task, TaskStatus


# --------- USERS ---------
def create_user(db: Session, user_in: schemas.UserCreate) -> User:
    exists = db.scalar(select(func.count()).select_from(User).where(User.username == user_in.username))
    if exists:
        raise ValueError("Username already registered")

    user = User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    user = db.scalar(select(User).where(User.username == username))
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


# --------- TASKS ---------
def create_task(db: Session, *, owner_id: uuid.UUID, task_in: schemas.TaskCreate) -> Task:
    task = Task(
        title=task_in.title,
        description=task_in.description,
        status=TaskStatus(task_in.status or "pending"),
        user_id=owner_id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_tasks(
    db: Session, *, owner_id: uuid.UUID, limit: int = 50, offset: int = 0
) -> Tuple[list[Task], int]:
    limit = max(1, min(limit, 100))  # proteger de límites abusivos
    offset = max(0, offset)

    q = select(Task).where(Task.user_id == owner_id).order_by(Task.created_at.desc()).limit(limit).offset(offset)
    items = list(db.scalars(q).all())

    total = db.scalar(select(func.count()).select_from(Task).where(Task.user_id == owner_id)) or 0
    return items, total


def get_task_by_id(db: Session, *, owner_id: uuid.UUID, task_id: uuid.UUID) -> Optional[Task]:
    return db.scalar(select(Task).where(Task.id == task_id, Task.user_id == owner_id))


def update_task(
    db: Session,
    *,
    owner_id: uuid.UUID,
    task_id: uuid.UUID,
    task_in: schemas.TaskUpdate,
) -> Optional[Task]:
    # Solo actualizamos columnas proporcionadas
    values = {}
    if task_in.title is not None:
        values["title"] = task_in.title
    if task_in.description is not None:
        values["description"] = task_in.description
    if task_in.status is not None:
        values["status"] = TaskStatus(task_in.status)

    if not values:
        return get_task_by_id(db, owner_id=owner_id, task_id=task_id)

    res = db.execute(
        update(Task).where(Task.id == task_id, Task.user_id == owner_id).values(**values).returning(Task)
    )
    obj = res.scalar_one_or_none()
    if obj:
        db.commit()
    return obj


def delete_task(db: Session, *, owner_id: uuid.UUID, task_id: uuid.UUID) -> bool:
    res = db.execute(delete(Task).where(Task.id == task_id, Task.user_id == owner_id))
    deleted = res.rowcount or 0
    if deleted:
        db.commit()
    return bool(deleted)
