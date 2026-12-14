from typing import Annotated

from fastapi import APIRouter, Depends

from .dependencies import get_task_store
from .models import Task
from .store import TaskStore

router = APIRouter()


@router.get("", summary="Listar tareas")
def list_tasks(store: Annotated[TaskStore, Depends(get_task_store)]) -> list[Task]:
    return store.list_all()
