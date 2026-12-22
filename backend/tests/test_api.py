import pytest
from sqlalchemy.pool import StaticPool

from app import create_app, db


@pytest.fixture()
def client():
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
            "SQLALCHEMY_ENGINE_OPTIONS": {
                "connect_args": {"check_same_thread": False},
                "poolclass": StaticPool,
            },
        }
    )
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["status"] == "healthy"
    assert payload["db"] == "connected"


def test_create_and_list_tasks(client):
    create_response = client.post(
        "/api/tasks",
        json={"title": "Write Dockerfiles", "description": "Frontend, backend, database"},
    )
    assert create_response.status_code == 201
    created = create_response.get_json()
    assert created["title"] == "Write Dockerfiles"

    list_response = client.get("/api/tasks")
    assert list_response.status_code == 200
    tasks = list_response.get_json()
    assert len(tasks) == 1
    assert tasks[0]["description"] == "Frontend, backend, database"


def test_reject_empty_title(client):
    response = client.post("/api/tasks", json={"title": "   "})
    assert response.status_code == 400


def test_toggle_and_delete_task(client):
    created = client.post("/api/tasks", json={"title": "Toggle me"}).get_json()
    task_id = created["id"]

    toggle_response = client.patch(f"/api/tasks/{task_id}/toggle")
    assert toggle_response.status_code == 200
    assert toggle_response.get_json()["completed"] is True

    stats = client.get("/api/stats").get_json()
    assert stats == {"total": 1, "done": 1, "pending": 0}

    delete_response = client.delete(f"/api/tasks/{task_id}")
    assert delete_response.status_code == 200
    assert client.get("/api/tasks").get_json() == []
