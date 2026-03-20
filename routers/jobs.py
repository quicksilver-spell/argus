import sqlite3
from fastapi import APIRouter, Depends, BackgroundTasks
from database import get_db
from services import collector

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.post("/run", status_code=202)
async def run_all(background_tasks: BackgroundTasks, db: sqlite3.Connection = Depends(get_db)):
    run_id = _create_run(db, "manual")
    background_tasks.add_task(_execute_run, db, run_id)
    return {"run_id": run_id, "status": "started"}


@router.post("/run/{app_id}", status_code=202)
async def run_single(app_id: int, background_tasks: BackgroundTasks, db: sqlite3.Connection = Depends(get_db)):
    run_id = _create_run(db, "manual")
    background_tasks.add_task(_execute_run, db, run_id, app_id)
    return {"run_id": run_id, "status": "started"}


@router.get("/runs")
def get_runs(db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute(
        "SELECT * FROM collection_runs ORDER BY started_at DESC LIMIT 50"
    ).fetchall()
    return [dict(r) for r in rows]


def _create_run(db: sqlite3.Connection, triggered_by: str) -> int:
    cursor = db.execute(
        "INSERT INTO collection_runs (triggered_by) VALUES (?)", (triggered_by,)
    )
    db.commit()
    return cursor.lastrowid


async def _execute_run(db: sqlite3.Connection, run_id: int, app_id: int | None = None) -> None:
    try:
        result = await collector.run_all(db)
        db.execute(
            """UPDATE collection_runs
               SET status = 'done', finished_at = datetime('now'), apps_processed = ?
               WHERE id = ?""",
            (result["apps_processed"], run_id),
        )
    except Exception as e:
        db.execute(
            "UPDATE collection_runs SET status = 'error', error_message = ? WHERE id = ?",
            (str(e), run_id),
        )
    db.commit()
