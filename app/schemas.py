"""
Esquemas Pydantic (request/response).
Compatibles con Pydantic v2.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional, Literal

from pydantic import BaseModel, Field, ConfigDict, constr


# --------- AUTH ---------
class UserCreate(BaseModel):
    username: constr(min_length=3, max_length=50)
    password: constr(min_length=6, max_length=128)
    email: Optional[str] = Field(default=None)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    username: str
    email: Optional[str] = None


class Token(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


# --------- TASKS ---------
class TaskBase(BaseModel):
    title: constr(min_length=1, max_length=200)
    description: Optional[constr(max_length=2000)] = None
    status: Optional[Literal["pending", "completed"]] = "pending"


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[constr(min_length=1, max_length=200)] = None
    description: Optional[constr(max_length=2000)] = None
    status: Optional[Literal["pending", "completed"]] = None


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    title: str
    description: Optional[str]
    status: str
    created_at: datetime
    user_id: uuid.UUID


class PaginatedTasks(BaseModel):
    items: list[TaskOut]
    total: int
    limit: int
    offset: int
