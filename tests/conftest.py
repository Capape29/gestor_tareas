import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.tasks.dependencies import get_task_store
from app.tasks.store import TaskStore


@pytest.fixture
def task_store():
    return TaskStore()


@pytest.fixture
def integration_client(task_store):
    original = app.state.task_store
    app.state.task_store = task_store
    try:
        with TestClient(app, raise_server_exceptions=False) as test_client:
            yield test_client
    finally:
        app.state.task_store = original


@pytest.fixture
def client(task_store, monkeypatch):
    monkeypatch.setitem(app.dependency_overrides, get_task_store, lambda: task_store)
    with TestClient(app) as test_client:
        yield test_client
