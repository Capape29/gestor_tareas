from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from uuid import UUID, uuid4

import pytest

from app.tasks.models import TaskCreate, TaskStatus

URL = "/api/tasks"
STATES = ("pendiente", "en progreso", "completada")


@pytest.mark.parametrize("initial", STATES)
@pytest.mark.parametrize("target", STATES)
def test_all_transitions(client, task_store, initial, target):
    other = task_store.create(TaskCreate(title="Otra"))
    created = client.post(
        URL, json={"title": "Informe", "description": "Borrador", "priority": "alta"}
    ).json()
    path = f"{URL}/{created['id']}"
    assert client.patch(path, json={"status": initial}).status_code == 200
    original = next(task for task in task_store._tasks.values() if task.id != other.id)
    assert original.status == initial

    response = client.patch(path, json={"status": target})

    assert response.status_code == 200
    assert response.json() == {**created, "status": target}
    assert original.status == initial
    assert task_store._tasks[original.id].model_dump(mode="json") == response.json()
    assert task_store._tasks[other.id] is other


@pytest.mark.parametrize("task_id, code", [(str(uuid4()), 404), ("incorrecto", 422)])
def test_invalid_identifier(client, task_store, task_id, code):
    task = task_store.create(TaskCreate(title="Existente"))
    response = client.patch(f"{URL}/{task_id}", json={"status": "completada"})
    assert response.status_code == code
    assert task_store._tasks == {task.id: task}


@pytest.mark.parametrize(
    "payload",
    [
        {}, {"status": None}, {"status": 1}, {"status": "cerrada"},
        {"status": "en_progreso"}, {"status": "completada", "title": "Cambio"},
    ],
)
def test_invalid_body(client, task_store, payload):
    task = task_store.create(TaskCreate(title="Existente"))
    other = task_store.create(TaskCreate(title="Otra"))
    response = client.patch(f"{URL}/{task.id}", json=payload)
    assert response.status_code == 422
    assert task_store._tasks == {task.id: task, other.id: other}


@pytest.mark.parametrize(
    "payload, field",
    [
        (b'{"status":1e400}', "status"),
        (br'{"status":"\ud800"}', "status"),
        (b'{"status":"completada","extra":1e400}', "extra"),
    ],
)
def test_unserializable_input(integration_client, task_store, payload, field):
    task = task_store.create(TaskCreate(title="Existente"))
    response = integration_client.patch(
        f"{URL}/{task.id}", content=payload, headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 422
    assert any(error["loc"] == ["body", field] for error in response.json()["detail"])
    assert task_store._tasks == {task.id: task}


@pytest.mark.parametrize("field", ["status", "extra"])
def test_deep_validation_error(integration_client, task_store, field):
    task = task_store.create(TaskCreate(title="Existente"))
    nested = b"[" * 970 + b"0" + b"]" * 970
    prefix = b'{"status":' if field == "status" else b'{"status":"completada","extra":'
    response = integration_client.patch(
        f"{URL}/{task.id}",
        content=prefix + nested + b"}",
        headers={"Content-Type": "application/json"},
    )
    assert task_store._tasks == {task.id: task}
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]


@pytest.mark.parametrize("payload, code", [(b"\xff", 400), (b"{", 422)])
def test_body_processing_errors(integration_client, task_store, payload, code):
    existing = task_store.create(TaskCreate(title="Existente"))
    response = integration_client.patch(
        f"{URL}/{existing.id}", content=payload, headers={"Content-Type": "application/json"}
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


def test_real_store(integration_client, task_store):
    created = integration_client.post(URL, json={"title": "Informe", "priority": "alta"})
    assert created.status_code == 201
    data = created.json()
    task_id = UUID(data["id"])
    assert data["status"] == "pendiente"
    assert task_store._tasks[task_id].model_dump(mode="json") == data
    response = integration_client.patch(
        f"{URL}/{task_id}", json={"status": "completada"}
    )
    assert response.status_code == 200
    assert response.json() == {**data, "status": "completada"}
    assert task_store._tasks[task_id].model_dump(mode="json") == response.json()
    assert task_store._tasks[task_id].status is TaskStatus.COMPLETED


@pytest.mark.parametrize("exists", [True, False])
def test_update_holds_one_lock(task_store, monkeypatch, exists):
    task = task_store.create(TaskCreate(title="Existente"))
    task_id = task.id if exists else uuid4()
    lock = task_store._lock
    events = []

    @contextmanager
    def tracked_lock():
        with lock:
            events.append("enter")
            try:
                yield
            finally:
                events.append("exit")

    class CheckedTasks(dict):
        def get(self, key, default=None):
            assert lock.locked()
            events.append("read")
            return super().get(key, default)

        def __setitem__(self, key, value):
            assert lock.locked()
            events.append("write")
            super().__setitem__(key, value)

    monkeypatch.setattr(task_store, "_lock", tracked_lock())
    monkeypatch.setattr(task_store, "_tasks", CheckedTasks(task_store._tasks))
    result = task_store.update_status(task_id, TaskStatus.COMPLETED)
    assert not lock.locked()
    if exists:
        assert events == ["enter", "read", "write", "exit"]
        assert result is task_store._tasks[task_id]
    else:
        assert events == ["enter", "read", "exit"]
        assert result is None
        assert task_store._tasks == {task.id: task}


def test_concurrent_updates(task_store):
    task = task_store.create(TaskCreate(title="Concurrente"))
    statuses = list(TaskStatus) * 10
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda s: task_store.update_status(task.id, s), statuses))

    assert [result.status for result in results] == statuses
    assert all(result.id == task.id for result in results)
    assert task_store._tasks[task.id] in results
    assert task.status is TaskStatus.PENDING
