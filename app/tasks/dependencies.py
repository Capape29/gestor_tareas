from fastapi import Request

from .store import TaskStore


def get_task_store(request: Request) -> TaskStore:
    return request.app.state.task_store
