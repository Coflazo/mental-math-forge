from .. import db
from ..models import MODULE_BY_ID, USER_ID


def _accuracy(correct, total):
    return round((correct / total * 100) if total else 0, 2)


def _module_stat_dict(row):
    module_id = row["id"]
    metadata = MODULE_BY_ID.get(module_id, {})
    return {
        "module_id": module_id,
        "chapter_id": row["chapter_id"],
        "title": row["title"],
        "description": row["description"],
        "example": row["example"],
        "group": metadata.get("group", "Modules"),
        "method_tags": metadata.get("method_tags", []),
        "total_questions": row["total_questions"] or 0,
        "correct_answers": row["correct_answers"] or 0,
        "wrong_answers": row["wrong_answers"] or 0,
        "accuracy": round(row["accuracy"] or 0, 2),
        "average_time_ms": round(row["average_time_ms"] or 0, 2),
        "best_streak": row["best_streak"] or 0,
        "last_practiced_at": row["last_practiced_at"],
    }


def get_profile():
    with db.connect() as conn:
        user = conn.execute(
            "SELECT id, display_name, created_at FROM users WHERE id = ?",
            (USER_ID,),
        ).fetchone()
        totals = conn.execute(
            """
            SELECT
                COALESCE(SUM(total_questions), 0) AS total_questions,
                COALESCE(SUM(correct_answers), 0) AS correct_answers,
                COALESCE(SUM(duration_seconds), 0) AS total_duration_seconds,
                COUNT(*) AS total_sessions,
                COALESCE(MAX(best_streak), 0) AS best_streak
            FROM sessions
            WHERE user_id = ?
            """,
            (USER_ID,),
        ).fetchone()
    total_questions = totals["total_questions"]
    correct = totals["correct_answers"]
    return {
        "id": user["id"],
        "display_name": user["display_name"],
        "created_at": user["created_at"],
        "total_questions": total_questions,
        "overall_accuracy": _accuracy(correct, total_questions),
        "total_practice_seconds": totals["total_duration_seconds"],
        "total_sessions": totals["total_sessions"],
        "best_streak": totals["best_streak"],
    }


def get_chapters():
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT * FROM chapters ORDER BY sort_order ASC"
        ).fetchall()
    return {"chapters": [dict(row) for row in rows]}


def get_modules(chapter_id):
    with db.connect() as conn:
        rows = conn.execute(
            """
            SELECT m.*, ms.total_questions, ms.correct_answers, ms.wrong_answers,
                   ms.accuracy, ms.average_time_ms, ms.best_streak, ms.last_practiced_at
            FROM modules m
            LEFT JOIN module_stats ms ON ms.module_id = m.id AND ms.user_id = ?
            WHERE m.chapter_id = ? AND m.is_active = 1
            ORDER BY m.sort_order ASC
            """,
            (USER_ID, chapter_id),
        ).fetchall()
    return {"modules": [_module_stat_dict(row) for row in rows]}


def get_overview():
    today = db.now_iso()[:10]
    with db.connect() as conn:
        today_row = conn.execute(
            """
            SELECT
                COUNT(*) AS questions,
                COALESCE(SUM(is_correct), 0) AS correct,
                COALESCE(AVG(time_ms), 0) AS average_time_ms
            FROM attempts
            WHERE answered_at LIKE ?
            """,
            (f"{today}%",),
        ).fetchone()

        overall_row = conn.execute(
            """
            SELECT
                COALESCE(SUM(total_questions), 0) AS total_questions,
                COALESCE(SUM(correct_answers), 0) AS correct_answers,
                COALESCE(SUM(duration_seconds), 0) AS practice_seconds,
                COALESCE(MAX(best_streak), 0) AS best_streak,
                COUNT(*) AS total_sessions
            FROM sessions
            WHERE user_id = ?
            """,
            (USER_ID,),
        ).fetchone()

        current_streak_row = conn.execute(
            """
            SELECT is_correct
            FROM attempts
            ORDER BY rowid DESC
            LIMIT 200
            """
        ).fetchall()
        current_streak = 0
        for row in current_streak_row:
            if row["is_correct"]:
                current_streak += 1
            else:
                break

        modules = conn.execute(
            """
            SELECT m.title, ms.*
            FROM module_stats ms
            JOIN modules m ON m.id = ms.module_id
            WHERE ms.user_id = ?
            """,
            (USER_ID,),
        ).fetchall()
        practiced = [row for row in modules if row["total_questions"]]
        weakest = min(practiced, key=lambda row: row["accuracy"], default=None)
        fastest = min(practiced, key=lambda row: row["average_time_ms"], default=None)
        most = max(practiced, key=lambda row: row["total_questions"], default=None)
        chapter_1_accuracy = _chapter_accuracy(conn, "chapter_1")
        method_stats = _method_stats(conn)

        recent = conn.execute(
            """
            SELECT s.*, m.title AS module_title, c.title AS chapter_title
            FROM sessions s
            JOIN modules m ON m.id = s.module_id
            JOIN chapters c ON c.id = s.chapter_id
            WHERE s.user_id = ?
            ORDER BY s.started_at DESC
            LIMIT 5
            """,
            (USER_ID,),
        ).fetchall()

    return {
        "today": {
            "questions": today_row["questions"],
            "correct": today_row["correct"],
            "accuracy": _accuracy(today_row["correct"], today_row["questions"]),
            "average_time_ms": round(today_row["average_time_ms"] or 0, 2),
            "current_streak": current_streak,
        },
        "overall": {
            "total_questions": overall_row["total_questions"],
            "correct_answers": overall_row["correct_answers"],
            "accuracy": _accuracy(
                overall_row["correct_answers"], overall_row["total_questions"]
            ),
            "practice_seconds": overall_row["practice_seconds"],
            "total_sessions": overall_row["total_sessions"],
            "best_streak": overall_row["best_streak"],
        },
        "highlights": {
            "weakest_module": _highlight(weakest),
            "fastest_module": _highlight(fastest),
            "most_practiced_module": _highlight(most),
            "chapter_1_accuracy": chapter_1_accuracy,
            "addition_accuracy": method_stats.get("addition", 0),
            "subtraction_accuracy": method_stats.get("subtraction", 0),
            "complement_accuracy": method_stats.get("complement", 0),
            "rounding_method_accuracy": method_stats.get("rounding", 0),
            "left_to_right_method_accuracy": method_stats.get("left_to_right", 0),
        },
        "recent_sessions": [_session_row(row) for row in recent],
    }


def _chapter_accuracy(conn, chapter_id):
    row = conn.execute(
        """
        SELECT
            COALESCE(SUM(total_questions), 0) AS total,
            COALESCE(SUM(correct_answers), 0) AS correct
        FROM sessions
        WHERE user_id = ? AND chapter_id = ?
        """,
        (USER_ID, chapter_id),
    ).fetchone()
    return _accuracy(row["correct"], row["total"])


def _method_stats(conn):
    rows = conn.execute(
        """
        SELECT q.module_id, a.is_correct
        FROM attempts a
        JOIN questions q ON q.id = a.question_id
        """
    ).fetchall()
    buckets = {
        "addition": [0, 0],
        "subtraction": [0, 0],
        "complement": [0, 0],
        "rounding": [0, 0],
        "left_to_right": [0, 0],
    }
    for row in rows:
        tags = MODULE_BY_ID.get(row["module_id"], {}).get("method_tags", [])
        for tag in tags:
            if tag in buckets:
                buckets[tag][0] += int(row["is_correct"])
                buckets[tag][1] += 1
    return {key: _accuracy(correct, total) for key, (correct, total) in buckets.items()}


def _highlight(row):
    if row is None:
        return None
    return {
        "module_id": row["module_id"],
        "title": row["title"],
        "total_questions": row["total_questions"],
        "accuracy": round(row["accuracy"] or 0, 2),
        "average_time_ms": round(row["average_time_ms"] or 0, 2),
    }


def _session_row(row):
    return {
        "session_id": row["id"],
        "started_at": row["started_at"],
        "ended_at": row["ended_at"],
        "duration_seconds": row["duration_seconds"],
        "chapter_id": row["chapter_id"],
        "chapter_title": row["chapter_title"],
        "module_id": row["module_id"],
        "module_title": row["module_title"],
        "questions": row["total_questions"],
        "correct": row["correct_answers"],
        "wrong": row["wrong_answers"],
        "accuracy": round(row["accuracy"], 2),
        "average_time_ms": round(row["average_time_ms"], 2),
        "best_streak": row["best_streak"],
    }


def get_chapter_stats(chapter_id):
    modules = get_modules(chapter_id)["modules"]
    total = sum(module["total_questions"] for module in modules)
    correct = sum(module["correct_answers"] for module in modules)
    return {
        "chapter_id": chapter_id,
        "total_questions": total,
        "correct_answers": correct,
        "accuracy": _accuracy(correct, total),
        "modules": modules,
    }


def get_module_stats(module_id):
    with db.connect() as conn:
        row = conn.execute(
            """
            SELECT m.*, ms.total_questions, ms.correct_answers, ms.wrong_answers,
                   ms.accuracy, ms.average_time_ms, ms.best_streak, ms.last_practiced_at
            FROM modules m
            LEFT JOIN module_stats ms ON ms.module_id = m.id AND ms.user_id = ?
            WHERE m.id = ?
            """,
            (USER_ID, module_id),
        ).fetchone()
    return _module_stat_dict(row) if row else None


def get_sessions():
    with db.connect() as conn:
        rows = conn.execute(
            """
            SELECT s.*, m.title AS module_title, c.title AS chapter_title
            FROM sessions s
            JOIN modules m ON m.id = s.module_id
            JOIN chapters c ON c.id = s.chapter_id
            WHERE s.user_id = ?
            ORDER BY s.started_at DESC
            """,
            (USER_ID,),
        ).fetchall()
    return {"sessions": [_session_row(row) for row in rows]}


def get_session_detail(session_id):
    with db.connect() as conn:
        session = conn.execute(
            """
            SELECT s.*, m.title AS module_title, c.title AS chapter_title
            FROM sessions s
            JOIN modules m ON m.id = s.module_id
            JOIN chapters c ON c.id = s.chapter_id
            WHERE s.id = ?
            """,
            (session_id,),
        ).fetchone()
        if session is None:
            return None
        attempts = conn.execute(
            """
            SELECT a.*, q.prompt, q.explanation
            FROM attempts a
            JOIN questions q ON q.id = a.question_id
            WHERE a.session_id = ?
            ORDER BY a.rowid ASC
            """,
            (session_id,),
        ).fetchall()
    detail = _session_row(session)
    detail["attempts"] = [
        {
            "prompt": row["prompt"],
            "user_answer": row["user_answer"],
            "correct_answer": row["correct_answer"],
            "is_correct": bool(row["is_correct"]),
            "time_ms": row["time_ms"],
            "answered_at": row["answered_at"],
            "explanation": row["explanation"],
        }
        for row in attempts
    ]
    return detail


def get_mistakes():
    with db.connect() as conn:
        rows = conn.execute(
            """
            SELECT a.*, q.prompt, q.explanation, q.method_id, q.steps_json,
                   m.title AS module_title, s.module_id, s.chapter_id
            FROM attempts a
            JOIN questions q ON q.id = a.question_id
            JOIN sessions s ON s.id = a.session_id
            JOIN modules m ON m.id = s.module_id
            WHERE a.is_correct = 0
            ORDER BY a.answered_at DESC
            LIMIT 200
            """
        ).fetchall()
    return {
        "mistakes": [
            {
                "answered_at": row["answered_at"],
                "chapter_id": row["chapter_id"],
                "module_id": row["module_id"],
                "module_title": row["module_title"],
                "prompt": row["prompt"],
                "user_answer": row["user_answer"],
                "correct_answer": row["correct_answer"],
                "time_ms": row["time_ms"],
                "explanation": row["explanation"],
                "method_id": row["method_id"],
                "steps": db.loads_operands(row["steps_json"] or "[]"),
                "likely_issue": _likely_issue(row["method_id"]),
            }
            for row in rows
        ]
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
