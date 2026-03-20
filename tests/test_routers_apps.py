def test_list_apps_empty(client):
    resp = client.get("/api/apps")
    assert resp.status_code == 200
    assert resp.json() == []


def test_create_app(client):
    resp = client.post("/api/apps", json={"name": "말해보카", "play_id": "com.test.app"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "말해보카"
    assert data["play_id"] == "com.test.app"
    assert data["is_active"] is True


def test_list_apps_returns_created(client):
    client.post("/api/apps", json={"name": "앱A", "play_id": "com.a.app"})
    client.post("/api/apps", json={"name": "앱B", "store_id": "111"})
    resp = client.get("/api/apps")
    assert len(resp.json()) == 2


def test_update_app(client):
    create_resp = client.post("/api/apps", json={"name": "앱A", "play_id": "com.a.app"})
    app_id = create_resp.json()["id"]

    resp = client.patch(f"/api/apps/{app_id}", json={"name": "앱A 수정"})
    assert resp.status_code == 200
    assert resp.json()["name"] == "앱A 수정"


def test_deactivate_app(client):
    create_resp = client.post("/api/apps", json={"name": "앱A", "play_id": "com.a.app"})
    app_id = create_resp.json()["id"]

    resp = client.patch(f"/api/apps/{app_id}", json={"is_active": False})
    assert resp.status_code == 200
    assert resp.json()["is_active"] is False


def test_delete_app(client):
    create_resp = client.post("/api/apps", json={"name": "앱A", "play_id": "com.a.app"})
    app_id = create_resp.json()["id"]

    resp = client.delete(f"/api/apps/{app_id}")
    assert resp.status_code == 204

    list_resp = client.get("/api/apps")
    assert all(a["id"] != app_id for a in list_resp.json())


def test_create_app_missing_name(client):
    resp = client.post("/api/apps", json={"play_id": "com.test.app"})
    assert resp.status_code == 422
