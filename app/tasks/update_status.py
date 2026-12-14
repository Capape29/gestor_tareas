import json
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute
from pydantic import BaseModel, ConfigDict

from .dependencies import get_task_store
from .models import Task, TaskStatus
from .store import TaskStore


class TaskStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: TaskStatus


class _UpdateStatusRoute(APIRoute):
    def get_route_handler(self):
        handle = super().get_route_handler()

        async def handle_update(request: Request) -> Response:
            try:
                return await handle(request)
            except RequestValidationError as exc:
                try:
                    return await request_validation_exception_handler(request, exc)
                except (ValueError, RecursionError):
                    # Omitir entradas no codificables o demasiado profundas.
                    return _safe_validation_response(exc)

        return handle_update


def _safe_validation_response(exc: RequestValidationError) -> Response:
    detail = [
        {key: error[key] for key in ("type", "loc", "msg")} for error in exc.errors()
    ]
    return Response(
        json.dumps({"detail": detail}, ensure_ascii=True),
        status_code=422,
        media_type="application/json",
    )


router = APIRouter(route_class=_UpdateStatusRoute)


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
