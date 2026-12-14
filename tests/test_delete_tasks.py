from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Barrier
from uuid import UUID, uuid4

import pytest

from app.tasks.models import TaskCreate


def test_store_delete(task_store):
    task = task_store.create(TaskCreate(title="Preparar borrador"))

    assert task_store.delete(task.id) is True
    assert task.id not in task_store._tasks
    assert task_store.delete(task.id) is False


def test_delete_preserves_other_tasks(client, task_store):
    first = task_store.create(TaskCreate(title="Primera", description="Borrador"))
    target = task_store.create(TaskCreate(title="Segunda"))
    last = task_store.create(TaskCreate(title="Tercera", priority="alta"))

    response = client.delete(f"/api/tasks/{target.id}")

    assert response.status_code == 204
    assert response.content == b""
    assert task_store._tasks == {first.id: first, last.id: last}


def test_delete_created_task_twice(integration_client, task_store):
    created = integration_client.post("/api/tasks", json={"title": "Revisar informe"})
    assert created.status_code == 201
    url = f"/api/tasks/{created.json()['id']}"

    assert integration_client.delete(url).status_code == 204
    assert not task_store._tasks
    response = integration_client.delete(url)
    assert response.status_code == 404
    assert response.json() == {"detail": "Tarea no encontrada"}
    assert not task_store._tasks


@pytest.mark.parametrize("missing_id", [uuid4(), UUID(int=0)])
def test_delete_missing_task_preserves_store(client, task_store, missing_id):
    existing = task_store.create(TaskCreate(title="Conservar"))

    response = client.delete(f"/api/tasks/{missing_id}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Tarea no encontrada"}
    assert task_store._tasks == {existing.id: existing}


@pytest.mark.parametrize("invalid_id", ["invalido", "123", "00000000-0000-0000-0000-00000000000z"])
def test_delete_invalid_uuid_returns_json(integration_client, task_store, invalid_id):
    existing = task_store.create(TaskCreate(title="Conservar"))

    response = integration_client.delete(f"/api/tasks/{invalid_id}")

    assert response.status_code == 422
    assert response.headers["content-type"].startswith("application/json")
    assert response.json()["detail"][0]["loc"] == ["path", "id"]
    assert task_store._tasks == {existing.id: existing}


def test_deleted_task_disappears_from_list(integration_client):
    client = integration_client
    tasks = []
    for title, priority in [("A", "alta"), ("B", "media"), ("C", "baja")]:
        data = {"title": title, "description": f"Tarea {title}", "priority": priority}
        created = client.post("/api/tasks", json=data)
        assert created.status_code == 201
        tasks.append(created.json())

    first, target, last = tasks
    updated = client.patch(f"/api/tasks/{first['id']}", json={"status": "en progreso"})
    assert updated.status_code == 200
    first["status"] = "en progreso"
    assert updated.json() == first

    def assert_listing(expected):
        response = client.get("/api/tasks")
        assert response.status_code == 200
        listing = response.json()
        assert isinstance(listing, list)
        assert sorted(listing, key=lambda task: task["title"]) == expected

    assert_listing([first, target, last])
    deleted = client.delete(f"/api/tasks/{target['id']}")
    assert deleted.status_code == 204
    assert deleted.content == b""
    assert_listing([first, last])

    for task in (first, last):
        assert client.delete(f"/api/tasks/{task['id']}").status_code == 204
    assert_listing([])


def test_concurrent_delete_succeeds_only_once(integration_client, task_store):
    task = task_store.create(TaskCreate(title="Eliminar una vez"))
    workers = 8
    start = Barrier(workers, timeout=10)

    def delete_once():
        start.wait()
        return integration_client.delete(f"/api/tasks/{task.id}").status_code

    with ThreadPoolExecutor(max_workers=workers) as pool:
        requests = [pool.submit(delete_once) for _ in range(workers)]
        statuses = [request.result() for request in requests]

    assert statuses.count(204) == 1
    assert statuses.count(404) == workers - 1
    assert task_store.list_all() == []


@pytest.mark.parametrize("exists", [True, False])
def test_delete_holds_one_lock(task_store, monkeypatch, exists):
    existing = task_store.create(TaskCreate(title="Existente"))
    target = existing.id if exists else uuid4()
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
        def pop(self, key, default=None):
            assert lock.locked()
            events.append(("pop", key))
            return super().pop(key, default)

    monkeypatch.setattr(task_store, "_tasks", CheckedTasks(task_store._tasks))
    monkeypatch.setattr(task_store, "_lock", tracked_lock())
    assert task_store.delete(target) is exists
    assert events == ["enter", ("pop", target), "exit"]
    assert not lock.locked()
    assert task_store._tasks == ({} if exists else {existing.id: existing})


def test_concurrent_patch_delete(integration_client, task_store):
    client = integration_client
    other = task_store.create(TaskCreate(title="Conservar"))
    change = {"status": "completada"}
    start = Barrier(2, timeout=10)

    def request(method, path, **kwargs):
        start.wait()
        return client.request(method, path, **kwargs)

    with ThreadPoolExecutor(max_workers=2) as pool:
        for index in range(10):
            task = task_store.create(TaskCreate(title=f"Eliminar {index}"))
            path = f"/api/tasks/{task.id}"
            patch = pool.submit(request, "PATCH", path, json=change)
            delete = pool.submit(request, "DELETE", path)
            updated = patch.result(timeout=15)
            deleted = delete.result(timeout=15)

            assert deleted.status_code == 204
            assert deleted.content == b""
            assert updated.status_code in (200, 404)
            if updated.status_code == 200:
                assert updated.json() == {**task.model_dump(mode="json"), **change}
            assert client.patch(path, json=change).status_code == 404
            listing = client.get("/api/tasks")
            assert listing.status_code == 200
            assert listing.json() == [other.model_dump(mode="json")]
            assert task_store.list_all() == [other]
