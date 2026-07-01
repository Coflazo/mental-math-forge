import uuid

from .. import db
from ..errors import ApiError
from ..models import USER_ID
from ..validators import parse_time_ms, parse_user_answer, require_fields


def _streaks(attempt_rows):
    current = 0
    best = 0
    for row in attempt_rows:
        if row["is_correct"]:
            current += 1
            best = max(best, current)
        else:
            current = 0
    return current, best


def _recompute_session(conn, session_id):
    attempts = conn.execute(
        """
        SELECT is_correct, time_ms
        FROM attempts
        WHERE session_id = ?
        ORDER BY rowid ASC
        """,
        (session_id,),
    ).fetchall()

    total = len(attempts)
    correct = sum(1 for row in attempts if row["is_correct"])
    wrong = total - correct
    accuracy = (correct / total * 100) if total else 0
    average_time_ms = (
        sum(row["time_ms"] for row in attempts) / total if total else 0
    )
    current_streak, best_streak = _streaks(attempts)

    conn.execute(
        """
        UPDATE sessions
        SET total_questions = ?,
            correct_answers = ?,
            wrong_answers = ?,
            accuracy = ?,
            average_time_ms = ?,
            current_streak = ?,
            best_streak = ?
        WHERE id = ?
        """,
        (
            total,
            correct,
            wrong,
            accuracy,
            average_time_ms,
            current_streak,
            best_streak,
            session_id,
        ),
    )

    return {
        "questions": total,
        "correct": correct,
        "wrong": wrong,
        "accuracy": round(accuracy, 2),
        "current_streak": current_streak,
        "average_time_ms": round(average_time_ms, 2),
        "best_streak": best_streak,
    }


def _recompute_module_stats(conn, chapter_id, module_id):
    rows = conn.execute(
        """
        SELECT a.is_correct, a.time_ms
        FROM attempts a
        JOIN questions q ON q.id = a.question_id
        WHERE q.chapter_id = ? AND q.module_id = ?
        ORDER BY a.rowid ASC
        """,
        (chapter_id, module_id),
    ).fetchall()
    total = len(rows)
    correct = sum(1 for row in rows if row["is_correct"])
    wrong = total - correct
    accuracy = (correct / total * 100) if total else 0
    average_time_ms = sum(row["time_ms"] for row in rows) / total if total else 0

    best_streak = conn.execute(
        """
        SELECT COALESCE(MAX(best_streak), 0) AS best_streak
        FROM sessions
        WHERE user_id = ? AND chapter_id = ? AND module_id = ?
        """,
        (USER_ID, chapter_id, module_id),
    ).fetchone()["best_streak"]
    last_practiced_at = conn.execute(
        """
        SELECT MAX(a.answered_at) AS last_practiced_at
        FROM attempts a
        JOIN questions q ON q.id = a.question_id
        WHERE q.chapter_id = ? AND q.module_id = ?
        """,
        (chapter_id, module_id),
    ).fetchone()["last_practiced_at"]

    conn.execute(
        """
        INSERT INTO module_stats (
            user_id, chapter_id, module_id, total_questions, correct_answers,
            wrong_answers, accuracy, average_time_ms, best_streak, last_practiced_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(user_id, chapter_id, module_id) DO UPDATE SET
            total_questions = excluded.total_questions,
            correct_answers = excluded.correct_answers,
            wrong_answers = excluded.wrong_answers,
            accuracy = excluded.accuracy,
            average_time_ms = excluded.average_time_ms,
            best_streak = excluded.best_streak,
            last_practiced_at = excluded.last_practiced_at
        """,
        (
            USER_ID,
            chapter_id,
            module_id,
            total,
            correct,
            wrong,
            accuracy,
            average_time_ms,
            best_streak,
            last_practiced_at,
        ),
    )


def check_answer(payload):
    require_fields(payload, ["session_id", "question_id", "user_answer", "time_ms"])
    session_id = payload["session_id"]
    question_id = payload["question_id"]
    user_answer = parse_user_answer(payload["user_answer"])
    time_ms = parse_time_ms(payload["time_ms"])

    with db.connect() as conn:
        question = conn.execute(
            """
            SELECT *
            FROM questions
            WHERE id = ? AND session_id = ?
            """,
            (question_id, session_id),
        ).fetchone()
        if question is None:
            raise ApiError(404, "Question not found.")

        session = conn.execute(
            """
            SELECT ended_at
            FROM sessions
            WHERE id = ?
            """,
            (session_id,),
        ).fetchone()
        if session is None:
            raise ApiError(404, "Session not found.")
        if session["ended_at"] is not None:
            raise ApiError(409, "Session has already ended.")

        correct_answer = question["correct_answer"]
        is_correct = int(user_answer == correct_answer)
        conn.execute(
            """
            INSERT INTO attempts (
                id, session_id, question_id, user_answer, correct_answer,
                is_correct, time_ms, answered_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(uuid.uuid4()),
                session_id,
                question_id,
                user_answer,
                correct_answer,
                is_correct,
                time_ms,
                db.now_iso(),
            ),
        )

        session_stats = _recompute_session(conn, session_id)
        _recompute_module_stats(conn, question["chapter_id"], question["module_id"])

    return {
        "correct": bool(is_correct),
        "user_answer": user_answer,
        "correct_answer": correct_answer,
        "time_ms": time_ms,
        "explanation": question["explanation"],
        "method_id": question["method_id"],
        "difficulty_level": question["difficulty_level"],
        "steps": db.loads_operands(question["steps_json"] or "[]"),
        "likely_issue": _likely_issue(question["method_id"]),
        "session_stats": session_stats,
    }


def _likely_issue(method_id):
    if not method_id:
        return None
    if "complement" in method_id:
        return "complement error"
    if "round" in method_id:
        return "rounding adjustment error"
    if "left_to_right" in method_id:
        return "place-value step error"
    return "calculation slip"
