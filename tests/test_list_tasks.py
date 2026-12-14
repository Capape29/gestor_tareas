from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from app.tasks.models import Task, TaskCreate


def test_list_tasks_empty(client):
    response = client.get("/api/tasks")

    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_returns_all_tasks(client, task_store):
    tasks = [
        task_store.create(TaskCreate(title="Preparar informe")),
        task_store.create(
            TaskCreate(title="Revisar informe", description="Leer borrador", priority="alta")
        ),
    ]

    response = client.get("/api/tasks")

    assert response.status_code == 200
    items = response.json()
    assert isinstance(items, list)
    assert len(items) == len(tasks)
    for task in tasks:
        assert task.model_dump(mode="json") in items


def test_list_tasks_after_creation(integration_client):
    created = integration_client.post("/api/tasks", json={"title": "Organizar reunión"})
    assert created.status_code == 201

    response = integration_client.get("/api/tasks")

    assert response.status_code == 200
    assert response.json() == [created.json()]


def test_list_all_returns_independent_list(task_store):
    task = task_store.create(TaskCreate(title="Preparar agenda"))

    items = task_store.list_all()
    items.clear()

    assert task_store.list_all() == [task]


def test_concurrent_post_get(integration_client, task_store):
    existing = task_store.create(TaskCreate(title="Existente"))
    expected = {existing.id: existing}
    start = Barrier(2, timeout=10)

    def request(method, **kwargs):
        start.wait()
        return integration_client.request(method, "/api/tasks", **kwargs)

    def snapshot(response):
        assert response.status_code == 200
        items = response.json()
        assert isinstance(items, list)
        assert all(set(item) == set(Task.model_fields) for item in items)
        tasks = {task.id: task for task in map(Task.model_validate, items)}
        assert len(tasks) == len(items)
        return tasks

    with ThreadPoolExecutor(max_workers=2) as pool:
        for index in range(10):
            title = f"Nueva {index}"
            post = pool.submit(request, "POST", json={"title": title})
            get = pool.submit(request, "GET")
            created = post.result(timeout=15)
            assert created.status_code == 201
            task = Task.model_validate(created.json())
            assert task.title == title
            assert task.id not in expected
            after = {**expected, task.id: task}
            assert snapshot(get.result(timeout=15)) in (expected, after)
            expected = after

    assert snapshot(integration_client.get("/api/tasks")) == expected
