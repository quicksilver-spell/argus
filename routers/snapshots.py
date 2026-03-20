import sqlite3
from fastapi import APIRouter, Depends
from database import get_db

router = APIRouter(prefix="/api/apps", tags=["snapshots"])


@router.get("/{app_id}/snapshots")
def get_snapshots(app_id: int, db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute(
        "SELECT * FROM snapshots WHERE app_id = ? ORDER BY collected_at DESC",
        (app_id,),
    ).fetchall()
    return [dict(r) for r in rows]


@router.get("/{app_id}/changes")
def get_changes(app_id: int, db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute(
        "SELECT * FROM change_events WHERE app_id = ? ORDER BY detected_at DESC",
        (app_id,),
    ).fetchall()
    return [dict(r) for r in rows]


@router.get("/{app_id}/ads")
def get_ads(app_id: int, db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute(
        "SELECT * FROM ad_creatives WHERE app_id = ? ORDER BY collected_at DESC",
        (app_id,),
    ).fetchall()
    return [dict(r) for r in rows]
