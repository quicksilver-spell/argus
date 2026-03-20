import json
import pytest
import sqlite3
from unittest.mock import AsyncMock, patch, MagicMock
from database import create_tables


@pytest.fixture
def db():
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    create_tables(conn)
    conn.execute(
        "INSERT INTO competitor_apps (name, play_id, store_id) VALUES (?, ?, ?)",
        ("말해보카", "com.test.app", "123456789"),
    )
    conn.commit()
    return conn


PLAY_DATA = {
    "play_id": "com.test.app",
    "version": "1.1.0",
    "rating": 4.3,
    "review_count": 100,
    "description": "테스트 앱",
    "whats_new": "신기능",
    "icon_url": "https://example.com/icon.png",
    "screenshot_urls": [],
    "raw_json": json.dumps({"version": "1.1.0"}),
}

STORE_DATA = {
    "store_id": "123456789",
    "version": "1.1.0",
    "rating": 4.5,
    "review_count": 200,
    "description": "테스트 앱",
    "whats_new": "신기능",
    "icon_url": None,
    "screenshot_urls": [],
    "raw_json": json.dumps({"version": "1.1.0"}),
}


@pytest.mark.asyncio
async def test_run_all_creates_snapshots(db):
    with (
        patch("services.collector.google_play.fetch", new=AsyncMock(return_value=PLAY_DATA)),
        patch("services.collector.app_store.fetch", new=AsyncMock(return_value=STORE_DATA)),
        patch("services.collector.meta_ads.fetch", new=AsyncMock(return_value=[])),
        patch("services.collector.image_fetcher.download_icon", new=AsyncMock(return_value="/path/icon.png")),
        patch("services.collector.image_fetcher.download_screenshots", new=AsyncMock(return_value=[])),
        patch("services.collector.slack_notifier.notify", new=AsyncMock()),
    ):
        from services import collector
        await collector.run_all(db)

    rows = db.execute("SELECT * FROM snapshots").fetchall()
    assert len(rows) >= 1


@pytest.mark.asyncio
async def test_run_all_detects_changes_and_notifies(db):
    db.execute(
        """INSERT INTO snapshots (app_id, source, version, whats_new, raw_json)
           VALUES (1, 'google_play', '1.0.0', '이전 버전', '{}')"""
    )
    db.commit()

    new_play_data = {**PLAY_DATA, "version": "2.0.0", "whats_new": "대규모 업데이트"}

    mock_notify = AsyncMock()
    with (
        patch("services.collector.google_play.fetch", new=AsyncMock(return_value=new_play_data)),
        patch("services.collector.app_store.fetch", new=AsyncMock(return_value=None)),
        patch("services.collector.meta_ads.fetch", new=AsyncMock(return_value=[])),
        patch("services.collector.image_fetcher.download_icon", new=AsyncMock(return_value=None)),
        patch("services.collector.image_fetcher.download_screenshots", new=AsyncMock(return_value=[])),
        patch("services.collector.slack_notifier.notify", new=mock_notify),
    ):
        from services import collector
        import importlib
        importlib.reload(collector)
        await collector.run_all(db)

    mock_notify.assert_called_once()


@pytest.mark.asyncio
async def test_run_all_continues_on_app_error(db):
    db.execute(
        "INSERT INTO competitor_apps (name, play_id) VALUES (?, ?)",
        ("에러 앱", "com.error.app"),
    )
    db.commit()

    call_count = 0

    async def mock_fetch(play_id):
        nonlocal call_count
        call_count += 1
        if play_id == "com.error.app":
            raise Exception("scraper error")
        return PLAY_DATA

    with (
        patch("services.collector.google_play.fetch", new=mock_fetch),
        patch("services.collector.app_store.fetch", new=AsyncMock(return_value=None)),
        patch("services.collector.meta_ads.fetch", new=AsyncMock(return_value=[])),
        patch("services.collector.image_fetcher.download_icon", new=AsyncMock(return_value=None)),
        patch("services.collector.image_fetcher.download_screenshots", new=AsyncMock(return_value=[])),
        patch("services.collector.slack_notifier.notify", new=AsyncMock()),
    ):
        from services import collector
        import importlib
        importlib.reload(collector)
        await collector.run_all(db)

    assert call_count == 2
