import sqlite3
from fastapi import APIRouter, Depends, HTTPException
from database import get_db
from models.schemas import AppCreate, AppUpdate, AppResponse

router = APIRouter(prefix="/api/apps", tags=["apps"])


@router.get("", response_model=list[AppResponse])
def list_apps(db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute(
        "SELECT * FROM competitor_apps WHERE is_active = 1 ORDER BY id"
    ).fetchall()
    return [_row_to_response(r) for r in rows]


@router.post("", response_model=AppResponse, status_code=201)
def create_app(body: AppCreate, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.execute(
        "INSERT INTO competitor_apps (name, play_id, store_id, meta_page_id) VALUES (?, ?, ?, ?)",
        (body.name, body.play_id, body.store_id, body.meta_page_id),
    )
    db.commit()
    row = db.execute("SELECT * FROM competitor_apps WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return _row_to_response(row)


@router.patch("/{app_id}", response_model=AppResponse)
def update_app(app_id: int, body: AppUpdate, db: sqlite3.Connection = Depends(get_db)):
    _get_or_404(db, app_id)
    raw = body.model_dump(exclude_unset=True)
    updates = {k: (int(v) if k == "is_active" and isinstance(v, bool) else v) for k, v in raw.items() if v is not None}
    if not updates:
        row = db.execute("SELECT * FROM competitor_apps WHERE id = ?", (app_id,)).fetchone()
        return _row_to_response(row)

    set_clause = ", ".join(f"{k} = ?" for k in updates)
    db.execute(
        f"UPDATE competitor_apps SET {set_clause} WHERE id = ?",
        (*updates.values(), app_id),
    )
    db.commit()
    row = db.execute("SELECT * FROM competitor_apps WHERE id = ?", (app_id,)).fetchone()
    return _row_to_response(row)


@router.delete("/{app_id}", status_code=204)
def delete_app(app_id: int, db: sqlite3.Connection = Depends(get_db)):
    _get_or_404(db, app_id)
    db.execute("DELETE FROM competitor_apps WHERE id = ?", (app_id,))
    db.commit()


def _get_or_404(db: sqlite3.Connection, app_id: int):
    row = db.execute("SELECT id FROM competitor_apps WHERE id = ?", (app_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="App not found")
    return row


def _row_to_response(row) -> AppResponse:
    d = dict(row)
    return AppResponse(
        id=d["id"],
        name=d["name"],
        play_id=d.get("play_id"),
        store_id=d.get("store_id"),
        meta_page_id=d.get("meta_page_id"),
        is_active=bool(d["is_active"]),
        created_at=d["created_at"],
    )
