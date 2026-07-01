import json
import sqlite3
from datetime import datetime
from pathlib import Path

from .models import CHAPTERS, DISPLAY_NAME, MODULES, USER_ID

ROOT_DIR = Path(__file__).resolve().parents[1]
DB_PATH = ROOT_DIR / "data" / "mental_math.db"


def now_iso():
    return datetime.now().isoformat(timespec="seconds")


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def row_to_dict(row):
    return dict(row) if row is not None else None


def init_db():
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                display_name TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS chapters (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                sort_order INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS modules (
                id TEXT PRIMARY KEY,
                chapter_id TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                example TEXT NOT NULL,
                sort_order INTEGER NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                chapter_id TEXT NOT NULL,
                module_id TEXT NOT NULL,
                started_at TEXT NOT NULL,
                ended_at TEXT,
                duration_seconds INTEGER DEFAULT 0,
                total_questions INTEGER DEFAULT 0,
                correct_answers INTEGER DEFAULT 0,
                wrong_answers INTEGER DEFAULT 0,
                accuracy REAL DEFAULT 0,
                average_time_ms REAL DEFAULT 0,
                current_streak INTEGER DEFAULT 0,
                best_streak INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS questions (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                chapter_id TEXT NOT NULL,
                module_id TEXT NOT NULL,
                prompt TEXT NOT NULL,
                operands_json TEXT NOT NULL,
                correct_answer INTEGER NOT NULL,
                explanation TEXT NOT NULL,
                method_id TEXT,
                difficulty_level TEXT,
                steps_json TEXT,
                generated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS attempts (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                question_id TEXT NOT NULL,
                user_answer INTEGER,
                correct_answer INTEGER NOT NULL,
                is_correct INTEGER NOT NULL,
                time_ms INTEGER NOT NULL,
                answered_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS module_stats (
                user_id TEXT NOT NULL,
                chapter_id TEXT NOT NULL,
                module_id TEXT NOT NULL,
                total_questions INTEGER DEFAULT 0,
                correct_answers INTEGER DEFAULT 0,
                wrong_answers INTEGER DEFAULT 0,
                accuracy REAL DEFAULT 0,
                average_time_ms REAL DEFAULT 0,
                best_streak INTEGER DEFAULT 0,
                last_practiced_at TEXT,
                PRIMARY KEY (user_id, chapter_id, module_id)
            );
            """
        )

        _ensure_column(conn, "questions", "method_id", "TEXT")
        _ensure_column(conn, "questions", "difficulty_level", "TEXT")
        _ensure_column(conn, "questions", "steps_json", "TEXT")

        created_at = now_iso()
        conn.execute(
            """
            INSERT OR IGNORE INTO users (id, display_name, created_at)
            VALUES (?, ?, ?)
            """,
            (USER_ID, DISPLAY_NAME, created_at),
        )

        for chapter in CHAPTERS:
            conn.execute(
                """
                INSERT INTO chapters (id, title, description, sort_order)
                VALUES (:id, :title, :description, :sort_order)
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    description = excluded.description,
                    sort_order = excluded.sort_order
                """,
                chapter,
            )

        for module in MODULES:
            conn.execute(
                """
                INSERT INTO modules (id, chapter_id, title, description, example, sort_order, is_active)
                VALUES (:id, :chapter_id, :title, :description, :example, :sort_order, 1)
                ON CONFLICT(id) DO UPDATE SET
                    chapter_id = excluded.chapter_id,
                    title = excluded.title,
                    description = excluded.description,
                    example = excluded.example,
                    sort_order = excluded.sort_order,
                    is_active = 1
                """,
                module,
            )

        for module in MODULES:
            conn.execute(
                """
                INSERT OR IGNORE INTO module_stats (user_id, chapter_id, module_id)
                VALUES (?, ?, ?)
                """,
                (USER_ID, module["chapter_id"], module["id"]),
            )


def _ensure_column(conn, table, column, column_type):
    columns = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}
    if column not in columns:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {column_type}")


def dumps_json(value):
    return json.dumps(value, separators=(",", ":"))


def dumps_operands(operands):
    return dumps_json(operands)


def loads_operands(value):
    return json.loads(value)
