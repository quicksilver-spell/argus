import sqlite3
from pathlib import Path

DB_PATH = Path("/app/storage/data.db")


def get_connection() -> sqlite3.Connection:
    db_path = DB_PATH if DB_PATH.parent.exists() else Path("storage/data.db")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables(conn: sqlite3.Connection) -> None:
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS competitor_apps (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT NOT NULL,
            play_id      TEXT UNIQUE,
            store_id     TEXT UNIQUE,
            meta_page_id TEXT,
            is_active    INTEGER NOT NULL DEFAULT 1,
            created_at   TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS snapshots (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            app_id           INTEGER NOT NULL REFERENCES competitor_apps(id),
            collected_at     TEXT NOT NULL DEFAULT (datetime('now')),
            source           TEXT NOT NULL CHECK(source IN ('google_play','app_store')),
            version          TEXT,
            rating           REAL,
            review_count     INTEGER,
            description      TEXT,
            whats_new        TEXT,
            icon_path        TEXT,
            screenshots_json TEXT,
            raw_json         TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS change_events (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            app_id       INTEGER NOT NULL REFERENCES competitor_apps(id),
            snapshot_id  INTEGER NOT NULL REFERENCES snapshots(id),
            detected_at  TEXT NOT NULL DEFAULT (datetime('now')),
            field        TEXT NOT NULL,
            old_value    TEXT,
            new_value    TEXT,
            slack_sent   INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS ad_creatives (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            app_id       INTEGER NOT NULL REFERENCES competitor_apps(id),
            collected_at TEXT NOT NULL DEFAULT (datetime('now')),
            ad_id        TEXT NOT NULL UNIQUE,
            ad_type      TEXT,
            title        TEXT,
            body         TEXT,
            local_path   TEXT,
            raw_json     TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS collection_runs (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            started_at     TEXT NOT NULL DEFAULT (datetime('now')),
            finished_at    TEXT,
            triggered_by   TEXT NOT NULL CHECK(triggered_by IN ('scheduler','manual')),
            status         TEXT NOT NULL DEFAULT 'running',
            error_message  TEXT,
            apps_processed INTEGER DEFAULT 0
        );
    """)
    conn.commit()


_conn: sqlite3.Connection | None = None


def get_db() -> sqlite3.Connection:
    global _conn
    if _conn is None:
        _conn = get_connection()
        create_tables(_conn)
    return _conn
