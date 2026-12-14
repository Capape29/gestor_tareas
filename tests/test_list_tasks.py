from app.tasks.models import TaskCreate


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
