import json


def _seed_app(client):
    resp = client.post("/api/apps", json={"name": "말해보카", "play_id": "com.test.app"})
    return resp.json()["id"]


def _seed_snapshot(db, app_id, source="google_play", version="1.0.0"):
    db.execute(
        """INSERT INTO snapshots (app_id, source, version, whats_new, raw_json)
           VALUES (?, ?, ?, ?, ?)""",
        (app_id, source, version, "업데이트 내용", "{}"),
    )
    db.commit()


def _seed_change(db, app_id, snapshot_id, field="version", old="1.0.0", new="1.1.0"):
    db.execute(
        """INSERT INTO change_events (app_id, snapshot_id, field, old_value, new_value)
           VALUES (?, ?, ?, ?, ?)""",
        (app_id, snapshot_id, field, old, new),
    )
    db.commit()


def test_get_snapshots_empty(client, db):
    app_id = _seed_app(client)
    resp = client.get(f"/api/apps/{app_id}/snapshots")
    assert resp.status_code == 200
    assert resp.json() == []


def test_get_snapshots_returns_data(client, db):
    app_id = _seed_app(client)
    _seed_snapshot(db, app_id)
    resp = client.get(f"/api/apps/{app_id}/snapshots")
    assert len(resp.json()) == 1
    assert resp.json()[0]["version"] == "1.0.0"


def test_get_changes_empty(client, db):
    app_id = _seed_app(client)
    resp = client.get(f"/api/apps/{app_id}/changes")
    assert resp.status_code == 200
    assert resp.json() == []


def test_get_changes_returns_data(client, db):
    app_id = _seed_app(client)
    _seed_snapshot(db, app_id)
    snap_id = db.execute("SELECT id FROM snapshots LIMIT 1").fetchone()[0]
    _seed_change(db, app_id, snap_id)
    resp = client.get(f"/api/apps/{app_id}/changes")
    assert len(resp.json()) == 1
    assert resp.json()[0]["field"] == "version"


def test_get_ads_empty(client, db):
    app_id = _seed_app(client)
    resp = client.get(f"/api/apps/{app_id}/ads")
    assert resp.status_code == 200
    assert resp.json() == []
