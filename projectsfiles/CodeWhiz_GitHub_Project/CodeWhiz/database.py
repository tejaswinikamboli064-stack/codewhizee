import sqlite3
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple

DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DB_PATH = os.path.join(DB_DIR, "codewhiz.db")


def get_connection() -> sqlite3.Connection:
    """Establish and return a connection to the local SQLite database."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Initialize database tables for coding sessions and user settings."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS coding_sessions (
                session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_date TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL CHECK(duration_minutes > 0),
                programming_language TEXT NOT NULL,
                topic TEXT NOT NULL,
                notes TEXT DEFAULT ''
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT NOT NULL
            )
        """)
        cursor.execute("""
            INSERT OR IGNORE INTO user_settings (setting_key, setting_value)
            VALUES ('weekly_goal_minutes', '600')
        """)
        conn.commit()


def validate_session_input(
    session_date: str,
    duration_minutes: int,
    programming_language: str,
    topic: str
) -> Tuple[bool, str]:
    """Validate coding session input fields before database operations."""
    if not session_date or not str(session_date).strip():
        return False, "Session date is required."
    try:
        datetime.strptime(str(session_date).strip(), "%Y-%m-%d")
    except ValueError:
        return False, "Invalid date format. Expected YYYY-MM-DD."

    if duration_minutes is None or not isinstance(duration_minutes, (int, float)):
        return False, "Duration must be a valid number."
    if int(duration_minutes) <= 0:
        return False, "Duration must be greater than 0 minutes."
    if int(duration_minutes) > 1440:
        return False, "Duration cannot exceed 1440 minutes (24 hours) in a single session."

    if not programming_language or not programming_language.strip():
        return False, "Programming language is required."
    if not topic or not topic.strip():
        return False, "Practice topic is required."

    return True, "Valid"


def add_session(
    session_date: str,
    duration_minutes: int,
    programming_language: str,
    topic: str,
    notes: str = ""
) -> Tuple[bool, str]:
    """Insert a validated coding session into the database using parameterized queries."""
    is_valid, msg = validate_session_input(session_date, duration_minutes, programming_language, topic)
    if not is_valid:
        return False, msg

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO coding_sessions (session_date, duration_minutes, programming_language, topic, notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                str(session_date).strip(),
                int(duration_minutes),
                programming_language.strip(),
                topic.strip(),
                (notes or "").strip(),
            ),
        )
        conn.commit()
    return True, "Coding session recorded successfully!"


def get_all_sessions() -> List[Dict]:
    """Retrieve all coding sessions ordered by date descending."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT session_id, session_date, duration_minutes, programming_language, topic, notes
            FROM coding_sessions
            ORDER BY session_date DESC, session_id DESC
            """
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


def update_session(
    session_id: int,
    session_date: str,
    duration_minutes: int,
    programming_language: str,
    topic: str,
    notes: str = ""
) -> Tuple[bool, str]:
    """Update an existing coding session record."""
    is_valid, msg = validate_session_input(session_date, duration_minutes, programming_language, topic)
    if not is_valid:
        return False, msg

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE coding_sessions
            SET session_date = ?,
                duration_minutes = ?,
                programming_language = ?,
                topic = ?,
                notes = ?
            WHERE session_id = ?
            """,
            (
                str(session_date).strip(),
                int(duration_minutes),
                programming_language.strip(),
                topic.strip(),
                (notes or "").strip(),
                int(session_id),
            ),
        )
        conn.commit()
        if cursor.rowcount == 0:
            return False, "Session record not found."
    return True, "Session updated successfully!"


def delete_session(session_id: int) -> Tuple[bool, str]:
    """Delete a coding session record by ID."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM coding_sessions WHERE session_id = ?", (int(session_id),))
        conn.commit()
        if cursor.rowcount == 0:
            return False, "Session record not found."
    return True, "Session deleted successfully!"


def get_weekly_goal() -> int:
    """Retrieve the user's weekly coding target in minutes."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT setting_value FROM user_settings WHERE setting_key = 'weekly_goal_minutes'")
        row = cursor.fetchone()
        return int(row["setting_value"]) if row else 600


def set_weekly_goal(minutes: int) -> Tuple[bool, str]:
    """Update the weekly coding goal in minutes."""
    if minutes <= 0:
        return False, "Weekly goal must be greater than 0 minutes."
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO user_settings (setting_key, setting_value)
            VALUES ('weekly_goal_minutes', ?)
            ON CONFLICT(setting_key) DO UPDATE SET setting_value = excluded.setting_value
            """,
            (str(int(minutes)),),
        )
        conn.commit()
    return True, "Weekly goal updated!"


def seed_sample_data() -> int:
    """Populate realistic sample coding sessions for demonstration purposes."""
    today = datetime.now().date()
    sample_entries = [
        (today.strftime("%Y-%m-%d"), 95, "Python", "SQLite CRUD & Data Pipelines", "Built parameterized database layer and unit tests."),
        ((today - timedelta(days=1)).strftime("%Y-%m-%d"), 120, "C++", "Dynamic Programming - Knapsack Variants", "Solved 4 medium/hard problems with space optimization."),
        ((today - timedelta(days=2)).strftime("%Y-%m-%d"), 75, "Python", "Streamlit UI & Custom CSS", "Designed glassmorphism metric cards and responsive layouts."),
        ((today - timedelta(days=3)).strftime("%Y-%m-%d"), 60, "SQL", "Indexing & Query Optimization", "Analyzed EXPLAIN QUERY PLAN for multi-column indexes."),
        ((today - timedelta(days=4)).strftime("%Y-%m-%d"), 110, "Python", "Network Packet Sniffer Basics", "Explored socket programming and packet header parsing."),
        ((today - timedelta(days=5)).strftime("%Y-%m-%d"), 85, "JavaScript", "DOM Manipulation & Fetch API", "Built an interactive JSON visualizer for REST endpoints."),
        ((today - timedelta(days=7)).strftime("%Y-%m-%d"), 90, "C++", "Graph Traversal (BFS / Dijkstra)", "Implemented adjacency list shortest path algorithms."),
        ((today - timedelta(days=9)).strftime("%Y-%m-%d"), 65, "Linux / Bash", "Automated Log Parser Script", "Wrote awk/sed pipeline to flag failed SSH attempts."),
        ((today - timedelta(days=11)).strftime("%Y-%m-%d"), 100, "Python", "Pandas & Matplotlib Analytics", "Generated daily trend and language distribution charts."),
    ]
    count = 0
    for s_date, dur, lang, topic, notes in sample_entries:
        ok, _ = add_session(s_date, dur, lang, topic, notes)
        if ok:
            count += 1
    return count
