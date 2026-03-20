import json
import logging
import sqlite3
from pathlib import Path

from services import google_play, app_store, meta_ads, image_fetcher, slack_notifier
from services.change_detector import detect_changes

logger = logging.getLogger(__name__)

_DEFAULT_IMAGE_DIR = Path("/app/storage/images")
IMAGE_BASE_DIR = _DEFAULT_IMAGE_DIR if _DEFAULT_IMAGE_DIR.parent.exists() else Path("storage/images")


async def run_all(db: sqlite3.Connection) -> dict:
    rows = db.execute(
        "SELECT * FROM competitor_apps WHERE is_active = 1"
    ).fetchall()

    processed = 0
    for row in rows:
        try:
            await _collect_app(db, dict(row))
            processed += 1
        except Exception as e:
            logger.error("Failed to collect app %s: %s", row["name"], e)

    return {"apps_processed": processed}


async def _collect_app(db: sqlite3.Connection, app: dict) -> None:
    if app.get("play_id"):
        await _collect_play(db, app)

    if app.get("store_id"):
        await _collect_store(db, app)

    if app.get("meta_page_id"):
        await _collect_meta(db, app)


async def _collect_play(db: sqlite3.Connection, app: dict) -> None:
    data = await google_play.fetch(app["play_id"])

    icon_path = None
    if data.get("icon_url"):
        icon_path = await image_fetcher.download_icon(
            data["icon_url"], app["play_id"], base_dir=IMAGE_BASE_DIR
        )

    screenshot_paths = []
    if data.get("screenshot_urls"):
        screenshot_paths = await image_fetcher.download_screenshots(
            data["screenshot_urls"], app["play_id"], base_dir=IMAGE_BASE_DIR
        )

    prev = _get_latest_snapshot(db, app["id"], "google_play")
    cursor = db.execute(
        """INSERT INTO snapshots (app_id, source, version, rating, review_count,
           description, whats_new, icon_path, screenshots_json, raw_json)
           VALUES (?, 'google_play', ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            app["id"], data.get("version"), data.get("rating"),
            data.get("review_count"), data.get("description"), data.get("whats_new"),
            icon_path, json.dumps(screenshot_paths),
            data.get("raw_json", "{}"),
        ),
    )
    snapshot_id = cursor.lastrowid
    db.commit()

    changes = detect_changes(prev, data)
    if changes:
        _save_changes(db, app["id"], snapshot_id, changes)
        await slack_notifier.notify(app["name"], changes)


async def _collect_store(db: sqlite3.Connection, app: dict) -> None:
    data = await app_store.fetch(app["store_id"])
    if data is None:
        return

    prev = _get_latest_snapshot(db, app["id"], "app_store")
    cursor = db.execute(
        """INSERT INTO snapshots (app_id, source, version, rating, review_count,
           description, whats_new, raw_json) VALUES (?, 'app_store', ?, ?, ?, ?, ?, ?)""",
        (
            app["id"], data.get("version"), data.get("rating"),
            data.get("review_count"), data.get("description"), data.get("whats_new"),
            data.get("raw_json", "{}"),
        ),
    )
    snapshot_id = cursor.lastrowid
    db.commit()

    changes = detect_changes(prev, data)
    if changes:
        _save_changes(db, app["id"], snapshot_id, changes)


async def _collect_meta(db: sqlite3.Connection, app: dict) -> None:
    ads = await meta_ads.fetch(app["meta_page_id"])
    for ad in ads:
        try:
            db.execute(
                """INSERT OR IGNORE INTO ad_creatives
                   (app_id, ad_id, ad_type, title, body, raw_json)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (app["id"], ad["ad_id"], ad.get("ad_type"),
                 ad.get("title"), ad.get("body"), ad.get("raw_json", "{}")),
            )
        except Exception as e:
            logger.warning("Failed to save ad %s: %s", ad.get("ad_id"), e)
    db.commit()


def _get_latest_snapshot(db: sqlite3.Connection, app_id: int, source: str) -> dict | None:
    row = db.execute(
        """SELECT version, rating, review_count, whats_new, description
           FROM snapshots WHERE app_id = ? AND source = ?
           ORDER BY collected_at DESC LIMIT 1""",
        (app_id, source),
    ).fetchone()
    return dict(row) if row else None


def _save_changes(db: sqlite3.Connection, app_id: int, snapshot_id: int, changes: list[dict]) -> None:
    for change in changes:
        db.execute(
            """INSERT INTO change_events (app_id, snapshot_id, field, old_value, new_value)
               VALUES (?, ?, ?, ?, ?)""",
            (app_id, snapshot_id, change["field"], change.get("old_value"), change.get("new_value")),
        )
    db.commit()
