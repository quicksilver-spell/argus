import pytest
import respx
import httpx
from unittest.mock import patch


MOCK_ADS_RESPONSE = {
    "data": [
        {
            "id": "ad_001",
            "ad_creative_body": "지금 바로 시작하세요",
            "ad_creative_link_title": "말해보카",
            "ad_snapshot_url": "https://example.com/ad1.png",
            "ad_delivery_start_time": "2026-03-01",
        }
    ],
    "paging": {}
}


@pytest.mark.asyncio
@respx.mock
async def test_fetch_returns_ads():
    with patch.dict("os.environ", {"META_ACCESS_TOKEN": "test_token"}):
        respx.get("https://graph.facebook.com/v18.0/ads_archive").mock(
            return_value=httpx.Response(200, json=MOCK_ADS_RESPONSE)
        )
        from services import meta_ads
        import importlib
        importlib.reload(meta_ads)
        result = await meta_ads.fetch("page_123")

    assert len(result) == 1
    assert result[0]["ad_id"] == "ad_001"
    assert result[0]["body"] == "지금 바로 시작하세요"
    assert result[0]["title"] == "말해보카"


@pytest.mark.asyncio
async def test_fetch_returns_empty_when_no_token():
    with patch.dict("os.environ", {}, clear=True):
        import os
        os.environ.pop("META_ACCESS_TOKEN", None)
        from services import meta_ads
        import importlib
        importlib.reload(meta_ads)
        result = await meta_ads.fetch("page_123")

    assert result == []


@pytest.mark.asyncio
@respx.mock
async def test_fetch_respects_max_ads_cap():
    ads = [{"id": f"ad_{i:03d}", "ad_creative_body": f"광고 {i}", "ad_creative_link_title": None, "ad_snapshot_url": None} for i in range(150)]
    with patch.dict("os.environ", {"META_ACCESS_TOKEN": "test_token"}):
        respx.get("https://graph.facebook.com/v18.0/ads_archive").mock(
            return_value=httpx.Response(200, json={"data": ads, "paging": {}})
        )
        from services import meta_ads
        import importlib
        importlib.reload(meta_ads)
        result = await meta_ads.fetch("page_123", max_ads=100)

    assert len(result) <= 100
