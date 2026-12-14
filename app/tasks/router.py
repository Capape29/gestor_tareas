from fastapi import APIRouter

from . import create, delete

TASKS_PREFIX = "/api/tasks"

router = APIRouter(tags=["Tareas"])
router.include_router(create.router, prefix=TASKS_PREFIX)
router.include_router(delete.router, prefix=TASKS_PREFIX)
