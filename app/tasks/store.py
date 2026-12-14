from threading import Lock
from uuid import UUID, uuid4

from .models import Task, TaskCreate, TaskStatus


class TaskStore:
    def __init__(self) -> None:
        self._tasks: dict[UUID, Task] = {}
        self._lock = Lock()

    def create(self, data: TaskCreate) -> Task:
        with self._lock:
            task_id = uuid4()
            while task_id in self._tasks:
                task_id = uuid4()

            task = Task(
                id=task_id,
                title=data.title,
                description=data.description,
                priority=data.priority,
                status=TaskStatus.PENDING,
            )
            self._tasks[task_id] = task
            return task

    def delete(self, task_id: UUID) -> bool:
        with self._lock:
            return self._tasks.pop(task_id, None) is not None
