"""Store derived metrics only; never persist raw resume or job text."""
import json
from datetime import datetime, timezone
from uuid import uuid4
from app.core.database import connection


def save_analysis(analysis: dict) -> dict:
    record = {"id": str(uuid4()), "created_at": datetime.now(timezone.utc).isoformat(),
              "analysis": analysis}
    with connection() as db:
        db.execute("INSERT INTO analyses VALUES (?, ?, ?)",
                   (record["id"], record["created_at"],
                    json.dumps(analysis, allow_nan=False)))
    return record


def decode(row):
    return {"id": row["id"], "created_at": row["created_at"],
            "analysis": json.loads(row["payload"])}


def list_analyses(limit: int, offset: int) -> list[dict]:
    with connection() as db:
        rows = db.execute(
            "SELECT * FROM analyses ORDER BY created_at DESC, id DESC LIMIT ? OFFSET ?",
            (limit, offset)).fetchall()
        return [decode(row) for row in rows]


def get_analysis(record_id: str) -> dict | None:
    with connection() as db:
        row = db.execute("SELECT * FROM analyses WHERE id = ?", (record_id,)).fetchone()
        return decode(row) if row else None


def delete_analysis(record_id: str) -> bool:
    with connection() as db:
        return db.execute("DELETE FROM analyses WHERE id = ?", (record_id,)).rowcount == 1
