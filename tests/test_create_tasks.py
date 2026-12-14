from concurrent.futures import ThreadPoolExecutor
from uuid import UUID, uuid4

import pytest

from app.tasks.models import Task, TaskCreate
from app.tasks.store import TaskStore

URL = "/api/tasks"


@pytest.mark.parametrize(
    "payload, field",
    [
        (b'{"title":1e400}', "title"),
        (br'{"title":"\ud800"}', "title"),
        (b'{"title":"A","extra":1e400}', "extra"),
    ],
)
def test_unserializable_input_returns_422(integration_client, task_store, payload, field):
    existing = task_store.create(TaskCreate(title="Existente"))
    response = integration_client.post(
        URL, content=payload, headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 422
    assert any(error["loc"] == ["body", field] for error in response.json()["detail"])
    assert task_store._tasks == {existing.id: existing}


@pytest.mark.parametrize(
    "prefix, depth, location",
    [
        (b'{"title":', 970, ["body", "title"]),
        (b'{"title":"A","extra":', 970, ["body", "extra"]),
        (b"", 1200, ["body"]),
    ],
    ids=["title", "extra", "root"],
)
def test_deep_validation_error(integration_client, task_store, prefix, depth, location):
    existing = task_store.create(TaskCreate(title="Existente"))
    nested = b"[" * depth + b"0" + b"]" * depth
    payload = prefix + nested + b"}" if prefix else nested

    response = integration_client.post(
        URL, content=payload, headers={"Content-Type": "application/json"}
    )

    assert task_store.list_all() == [existing]
    assert response.status_code == 422
    assert response.headers["content-type"].startswith("application/json")
    error = response.json()["detail"][0]
    assert error["loc"] == location
    assert set(error) == {"type", "loc", "msg"}
    assert error["type"] and error["msg"]


@pytest.mark.parametrize("payload, code", [(b"\xff", 400), (b"{", 422)])
def test_body_processing_errors(integration_client, task_store, payload, code):
    existing = task_store.create(TaskCreate(title="Existente"))
    response = integration_client.post(
        URL, content=payload, headers={"Content-Type": "application/json"}
    )

    assert response.status_code == code
    assert response.headers["content-type"].startswith("application/json")
    detail = response.json()["detail"]
    if code == 422:
        assert detail[0]["type"] == "json_invalid"
        assert "input" in detail[0]
    else:
        assert isinstance(detail, str) and detail
    assert task_store.list_all() == [existing]


def test_real_dependency_uses_application_store(integration_client, task_store):
    response = integration_client.post(URL, json={"title": "Integración"})

    assert response.status_code == 201
    task = Task(**response.json())
    assert task_store._tasks == {task.id: task}


def test_concurrent_creations(client, task_store):
    titles = [f"Tarea {index}" for index in range(40)]

    def create(title):
        response = client.post(URL, json={"title": title})
        assert response.status_code == 201
        return Task(**response.json())

    with ThreadPoolExecutor(max_workers=8) as pool:
        tasks = list(pool.map(create, titles))

    assert [task.title for task in tasks] == titles
    assert len({task.id for task in tasks}) == len(titles)
    assert task_store._tasks == {task.id: task for task in tasks}


@pytest.mark.parametrize("priority", ["baja", "media", "alta"])
def test_create_task(client, task_store, priority):
    data = {
        "title": "  Preparar  informe  ",
        "description": "Revisar el borrador",
        "priority": priority,
    }
    response = client.post(URL, json=data)

    assert response.status_code == 201
    body = response.json()
    task_id = UUID(body["id"])
    assert task_id.version == 4
    assert body == {
        "id": str(task_id),
        "title": "Preparar  informe",
        "description": data["description"],
        "priority": priority,
        "status": "pendiente",
    }
    assert task_store._tasks == {task_id: Task(**body)}


def test_create_with_title_only(client):
    response = client.post(URL, json={"title": "Revisar"})

    assert response.status_code == 201
    body = response.json()
    assert body["description"] == ""
    assert body["priority"] == "media"
    assert body["status"] == "pendiente"


def test_repeated_titles_get_unique_ids(client, task_store):
    data = {"title": "Revisar"}
    first = client.post(URL, json=data)
    second = client.post(URL, json=data)

    assert first.status_code == second.status_code == 201
    assert first.json()["id"] != second.json()["id"]
    assert len(task_store._tasks) == 2


def test_collision_preserves_existing_task(task_store, monkeypatch):
    first_id, second_id = uuid4(), uuid4()
    ids = iter([first_id, first_id, second_id])
    monkeypatch.setattr("app.tasks.store.uuid4", lambda: next(ids))

    first = task_store.create(TaskCreate(title="Primera"))
    second = task_store.create(TaskCreate(title="Segunda"))

    assert first.id == first_id
    assert second.id == second_id
    assert task_store._tasks == {first_id: first, second_id: second}


@pytest.mark.parametrize(
    "data, field",
    [
        ({}, "title"),
        ({"title": ""}, "title"),
        ({"title": "  \t\n "}, "title"),
        ({"title": None}, "title"),
        ({"title": 42}, "title"),
        ({"title": "Prueba", "priority": "urgente"}, "priority"),
        ({"title": "Prueba", "priority": None}, "priority"),
        ({"title": "Prueba", "priority": 1}, "priority"),
        ({"title": "Prueba", "description": None}, "description"),
        ({"title": "Prueba", "description": 123}, "description"),
        ({"title": "Prueba", "id": str(uuid4())}, "id"),
        ({"title": "Prueba", "status": "pendiente"}, "status"),
        ({"title": "Prueba", "extra": True}, "extra"),
    ],
)
def test_invalid_input_preserves_tasks(client, task_store, data, field):
    existing = task_store.create(TaskCreate(title="Existente"))
    response = client.post(URL, json=data)

    assert response.status_code == 422
    assert any(error["loc"] == ["body", field] for error in response.json()["detail"])
    assert task_store._tasks == {existing.id: existing}


def test_stores_are_isolated(task_store):
    assert not task_store._tasks
    task_store.create(TaskCreate(title="Local"))
    assert not TaskStore()._tasks
