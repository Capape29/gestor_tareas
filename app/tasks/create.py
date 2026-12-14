from typing import Annotated

from fastapi import APIRouter, Depends, status

from .dependencies import get_task_store
from .models import Task, TaskCreate
from .store import TaskStore
from .validation import SafeValidationRoute

router = APIRouter(route_class=SafeValidationRoute)


@router.post("", status_code=status.HTTP_201_CREATED, summary="Crear tarea")
def create_task(
    data: TaskCreate, store: Annotated[TaskStore, Depends(get_task_store)]
) -> Task:
    return store.create(data)
