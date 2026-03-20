import pytest
from unittest.mock import patch, MagicMock


MOCK_APP_DATA = {
    "title": "말해보카",
    "version": "3.2.1",
    "score": 4.3,
    "reviews": 15000,
    "description": "영어 단어 학습 앱",
    "recentChanges": "버그 수정 및 성능 개선",
    "icon": "https://example.com/icon.png",
    "screenshots": [
        "https://example.com/ss1.png",
        "https://example.com/ss2.png",
    ],
}


@pytest.mark.asyncio
async def test_fetch_returns_normalized_data():
    with patch("google_play_scraper.app", return_value=MOCK_APP_DATA):
        from services.google_play import fetch
        result = await fetch("com.malhaeboca.app")

    assert result["version"] == "3.2.1"
    assert result["rating"] == 4.3
    assert result["review_count"] == 15000
    assert result["whats_new"] == "버그 수정 및 성능 개선"
    assert result["icon_url"] == "https://example.com/icon.png"
    assert len(result["screenshot_urls"]) == 2


@pytest.mark.asyncio
async def test_fetch_handles_missing_recent_changes():
    data = {**MOCK_APP_DATA, "recentChanges": None}
    with patch("google_play_scraper.app", return_value=data):
        from services.google_play import fetch
        result = await fetch("com.example.app")

    assert result["whats_new"] is None


@pytest.mark.asyncio
async def test_fetch_includes_raw_json():
    with patch("google_play_scraper.app", return_value=MOCK_APP_DATA):
        from services.google_play import fetch
        result = await fetch("com.malhaeboca.app")

    assert "raw_json" in result
    assert "말해보카" in result["raw_json"]
