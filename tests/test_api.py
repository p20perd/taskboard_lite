import tempfile
from pathlib import Path

from app import create_app


def make_client():
    tmp = tempfile.NamedTemporaryFile(delete=False)
    tmp.close()
    app = create_app({"TESTING": True, "DATABASE": Path(tmp.name), "SECRET_KEY": "test-secret"})
    return app.test_client()


def auth_headers(client):
    res = client.post("/api/auth/register", json={"username": "demo", "password": "demo"})
    assert res.status_code == 201
    token = res.get_json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_register_create_board_and_task_flow():
    client = make_client()
    headers = auth_headers(client)

    board_res = client.post("/api/boards", json={"title": "Πτυχιακή"}, headers=headers)
    assert board_res.status_code == 201
    board_id = board_res.get_json()["id"]

    task_res = client.post(f"/api/boards/{board_id}/tasks", json={"title": "Γράψιμο έκθεσης", "priority": 1}, headers=headers)
    assert task_res.status_code == 201
    task_id = task_res.get_json()["id"]

    move_res = client.patch(f"/api/tasks/{task_id}/move", json={"status": "done"}, headers=headers)
    assert move_res.status_code == 200

    stats = client.get(f"/api/boards/{board_id}/stats", headers=headers).get_json()
    assert stats["done"] == 1
    assert stats["total"] == 1


def test_protected_endpoint_requires_token():
    client = make_client()
    res = client.get("/api/boards")
    assert res.status_code == 401
