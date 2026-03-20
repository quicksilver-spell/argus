import pytest
import respx
import httpx


MOCK_ITUNES_RESPONSE = {
    "resultCount": 1,
    "results": [{
        "trackName": "말해보카",
        "version": "3.2.1",
        "averageUserRating": 4.5,
        "userRatingCount": 8000,
        "description": "영어 단어 앱",
        "releaseNotes": "신규 기능 추가",
        "artworkUrl512": "https://example.com/icon.png",
        "screenshotUrls": ["https://example.com/ss1.png"],
    }]
}


@pytest.mark.asyncio
@respx.mock
async def test_fetch_returns_normalized_data():
    respx.get("https://itunes.apple.com/lookup").mock(
        return_value=httpx.Response(200, json=MOCK_ITUNES_RESPONSE)
    )
    from services.app_store import fetch
    result = await fetch("123456789")

    assert result["version"] == "3.2.1"
    assert result["rating"] == 4.5
    assert result["review_count"] == 8000
    assert result["whats_new"] == "신규 기능 추가"
    assert result["icon_url"] == "https://example.com/icon.png"
    assert len(result["screenshot_urls"]) == 1


@pytest.mark.asyncio
@respx.mock
async def test_fetch_returns_none_when_not_found():
    respx.get("https://itunes.apple.com/lookup").mock(
        return_value=httpx.Response(200, json={"resultCount": 0, "results": []})
    )
    from services.app_store import fetch
    result = await fetch("999999999")

    assert result is None


@pytest.mark.asyncio
@respx.mock
async def test_fetch_handles_missing_release_notes():
    data = {
        "resultCount": 1,
        "results": [{**MOCK_ITUNES_RESPONSE["results"][0], "releaseNotes": None}]
    }
    respx.get("https://itunes.apple.com/lookup").mock(
        return_value=httpx.Response(200, json=data)
    )
    from services.app_store import fetch
    result = await fetch("123456789")

    assert result["whats_new"] is None
