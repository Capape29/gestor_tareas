from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict

from .dependencies import get_task_store
from .models import Task, TaskStatus
from .store import TaskStore
from .validation import SafeValidationRoute


class TaskStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: TaskStatus


router = APIRouter(route_class=SafeValidationRoute)


@router.patch("/{id}", summary="Actualizar el estado de una tarea")
def update_status(
    id: UUID,
    data: TaskStatusUpdate,
    store: Annotated[TaskStore, Depends(get_task_store)],
) -> Task:
    task = store.update_status(id, data.status)
    if task is None:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    return task
