from fastapi import APIRouter

from . import create, delete, list_tasks, update_status

TASKS_PREFIX = "/api/tasks"

router = APIRouter(tags=["Tareas"])
router.include_router(create.router, prefix=TASKS_PREFIX)
router.include_router(list_tasks.router, prefix=TASKS_PREFIX)
router.include_router(update_status.router, prefix=TASKS_PREFIX)
router.include_router(delete.router, prefix=TASKS_PREFIX)
