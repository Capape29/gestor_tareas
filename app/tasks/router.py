from fastapi import APIRouter

from . import create, list_tasks

TASKS_PREFIX = "/api/tasks"

router = APIRouter(tags=["Tareas"])
router.include_router(create.router, prefix=TASKS_PREFIX)
router.include_router(list_tasks.router, prefix=TASKS_PREFIX)
