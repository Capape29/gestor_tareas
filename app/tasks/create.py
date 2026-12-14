import json
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute

from .dependencies import get_task_store
from .models import Task, TaskCreate
from .store import TaskStore

class _CreateTaskRoute(APIRoute):
    def get_route_handler(self):
        handle = super().get_route_handler()

        async def handle_create(request: Request) -> Response:
            try:
                return await handle(request)
            except RequestValidationError as exc:
                try:
                    return await request_validation_exception_handler(request, exc)
                except ValueError:
                    # Un infinito o un sustituto Unicode aislado impide codificar
                    # el valor recibido. Conservamos solo el diagnóstico.
                    detail = [
                        {key: error[key] for key in ("type", "loc", "msg")}
                        for error in exc.errors()
                    ]
                    return Response(
                        json.dumps({"detail": detail}, ensure_ascii=True),
                        status_code=422,
                        media_type="application/json",
                    )

        return handle_create


router = APIRouter(route_class=_CreateTaskRoute)


@router.post("", status_code=status.HTTP_201_CREATED, summary="Crear tarea")
def create_task(
    data: TaskCreate, store: Annotated[TaskStore, Depends(get_task_store)]
) -> Task:
    return store.create(data)
