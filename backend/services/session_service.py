import uuid
from datetime import datetime

from .. import db
from ..errors import ApiError
from ..models import USER_ID
from ..validators import validate_chapter_module


def _duration_seconds(started_at, ended_at):
    started = datetime.fromisoformat(started_at)
    ended = datetime.fromisoformat(ended_at)
    return max(0, int((ended - started).total_seconds()))


def _session_summary(row):
    if row is None:
        raise ApiError(404, "Session not found.")
    return {
        "session_id": row["id"],
        "started_at": row["started_at"],
        "ended_at": row["ended_at"],
        "duration_seconds": row["duration_seconds"],
        "chapter_id": row["chapter_id"],
        "module_id": row["module_id"],
        "questions": row["total_questions"],
        "correct": row["correct_answers"],
        "wrong": row["wrong_answers"],
        "accuracy": round(row["accuracy"], 2),
        "average_time_ms": round(row["average_time_ms"], 2),
        "best_streak": row["best_streak"],
    }


def start_session(payload):
    chapter_id = payload.get("chapter_id")
    module_id = payload.get("module_id")
    validate_chapter_module(chapter_id, module_id)

    session_id = str(uuid.uuid4())
    started_at = db.now_iso()
    with db.connect() as conn:
        open_sessions = conn.execute(
            """
            SELECT id
            FROM sessions
            WHERE user_id = ? AND ended_at IS NULL
            """,
            (USER_ID,),
        ).fetchall()
        for session in open_sessions:
            _end_session_with_connection(conn, session["id"])

        conn.execute(
            """
            INSERT INTO sessions (id, user_id, chapter_id, module_id, started_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (session_id, USER_ID, chapter_id, module_id, started_at),
        )

    return {
        "session_id": session_id,
        "started_at": started_at,
        "chapter_id": chapter_id,
        "module_id": module_id,
    }


def _end_session_with_connection(conn, session_id):
    row = conn.execute(
        "SELECT * FROM sessions WHERE id = ?",
        (session_id,),
    ).fetchone()
    if row is None:
        raise ApiError(404, "Session not found.")
    if row["ended_at"] is not None:
        return row

    ended_at = db.now_iso()
    duration = _duration_seconds(row["started_at"], ended_at)
    conn.execute(
        """
        UPDATE sessions
        SET ended_at = ?, duration_seconds = ?
        WHERE id = ?
        """,
        (ended_at, duration, session_id),
    )
    return conn.execute("SELECT * FROM sessions WHERE id = ?", (session_id,)).fetchone()


def end_session(payload):
    session_id = payload.get("session_id")
    if not session_id:
        raise ApiError(400, "Missing session_id.")

    with db.connect() as conn:
        row = _end_session_with_connection(conn, session_id)
    return _session_summary(row)
