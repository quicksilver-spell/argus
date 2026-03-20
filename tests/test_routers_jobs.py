from unittest.mock import AsyncMock, patch


def test_run_all_returns_202(client):
    with patch("routers.jobs.collector.run_all", new=AsyncMock(return_value={"apps_processed": 0})):
        resp = client.post("/api/jobs/run")
    assert resp.status_code == 202


def test_run_all_creates_collection_run_record(client, db):
    with patch("routers.jobs.collector.run_all", new=AsyncMock(return_value={"apps_processed": 2})):
        client.post("/api/jobs/run")

    row = db.execute("SELECT * FROM collection_runs ORDER BY id DESC LIMIT 1").fetchone()
    assert row is not None
    assert row["triggered_by"] == "manual"
    assert row["status"] == "done"
    assert row["apps_processed"] == 2


def test_get_runs_returns_history(client, db):
    with patch("routers.jobs.collector.run_all", new=AsyncMock(return_value={"apps_processed": 1})):
        client.post("/api/jobs/run")
    resp = client.get("/api/jobs/runs")
    assert resp.status_code == 200
    assert len(resp.json()) >= 1
