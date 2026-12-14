from enum import StrEnum
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints


class TaskPriority(StrEnum):
    LOW = "baja"
    MEDIUM = "media"
    HIGH = "alta"


class TaskStatus(StrEnum):
    PENDING = "pendiente"
    IN_PROGRESS = "en progreso"
    COMPLETED = "completada"


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    description: str = ""
    priority: TaskPriority = TaskPriority.MEDIUM


class Task(TaskCreate):
    model_config = ConfigDict(frozen=True)

    id: UUID
    status: TaskStatus
