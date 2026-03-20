import asyncio
import json
import google_play_scraper


async def fetch(play_id: str) -> dict:
    raw = await asyncio.to_thread(
        google_play_scraper.app,
        play_id,
        lang="ko",
        country="kr",
    )
    return {
        "play_id": play_id,
        "version": raw.get("version"),
        "rating": raw.get("score"),
        "review_count": raw.get("reviews"),
        "description": raw.get("description"),
        "whats_new": raw.get("recentChanges"),
        "icon_url": raw.get("icon"),
        "screenshot_urls": raw.get("screenshots", []),
        "raw_json": json.dumps(raw, ensure_ascii=False),
    }
