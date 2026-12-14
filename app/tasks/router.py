from fastapi import APIRouter

from . import create

TASKS_PREFIX = "/api/tasks"

router = APIRouter(tags=["Tareas"])
router.include_router(create.router, prefix=TASKS_PREFIX)
