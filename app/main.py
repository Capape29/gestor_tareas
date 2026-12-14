from fastapi import FastAPI

from app.tasks.router import router as tasks_router
from app.tasks.store import TaskStore

app = FastAPI(title="Gestor de tareas")
app.state.task_store = TaskStore()
app.include_router(tasks_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
