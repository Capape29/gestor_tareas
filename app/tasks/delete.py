from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status

from .dependencies import get_task_store
from .store import TaskStore

router = APIRouter()


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar tarea")
def delete_task(
    id: UUID, store: Annotated[TaskStore, Depends(get_task_store)]
) -> Response:
    if not store.delete(id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Tarea no encontrada")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
