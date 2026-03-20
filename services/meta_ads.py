import json
import logging
import os
import httpx

logger = logging.getLogger(__name__)

META_API_URL = "https://graph.facebook.com/v18.0/ads_archive"


async def fetch(page_id: str, max_ads: int = 100) -> list[dict]:
    token = os.environ.get("META_ACCESS_TOKEN")
    if not token:
        logger.warning("META_ACCESS_TOKEN not set — skipping Meta ads collection")
        return []

    params = {
        "advertiser_page_ids": page_id,
        "ad_active_status": "ALL",
        "ad_reached_countries": "KR",
        "fields": "id,ad_creative_body,ad_creative_link_title,ad_snapshot_url,ad_delivery_start_time",
        "access_token": token,
        "limit": min(max_ads, 100),
    }

    async with httpx.AsyncClient() as client:
        resp = await client.get(META_API_URL, params=params)
        resp.raise_for_status()
        data = resp.json()

    ads = data.get("data", [])[:max_ads]
    return [
        {
            "ad_id": ad["id"],
            "title": ad.get("ad_creative_link_title"),
            "body": ad.get("ad_creative_body"),
            "snapshot_url": ad.get("ad_snapshot_url"),
            "raw_json": json.dumps(ad, ensure_ascii=False),
        }
        for ad in ads
    ]
