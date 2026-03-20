import json
import httpx

ITUNES_LOOKUP_URL = "https://itunes.apple.com/lookup"


async def fetch(store_id: str, country: str = "kr") -> dict | None:
    async with httpx.AsyncClient() as client:
        resp = await client.get(ITUNES_LOOKUP_URL, params={"id": store_id, "country": country})
        resp.raise_for_status()
        data = resp.json()

    if data["resultCount"] == 0:
        return None

    raw = data["results"][0]
    return {
        "store_id": store_id,
        "version": raw.get("version"),
        "rating": raw.get("averageUserRating"),
        "review_count": raw.get("userRatingCount"),
        "description": raw.get("description"),
        "whats_new": raw.get("releaseNotes"),
        "icon_url": raw.get("artworkUrl512"),
        "screenshot_urls": raw.get("screenshotUrls", []),
        "raw_json": json.dumps(raw, ensure_ascii=False),
    }
