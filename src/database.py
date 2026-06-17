"""SQLite layer — log journal entries and query mood trends over time."""

import sqlite3
from datetime import datetime, timezone
from typing import List, Tuple

from src.config import DB_PATH


def _connect() -> sqlite3.Connection:
    """Open a connection with row factory set to dict-like rows."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create the journal_log table if it doesn't exist yet."""
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS journal_log (
                id                 INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp          TEXT    NOT NULL,
                entry_text         TEXT    NOT NULL,
                predicted_mood     TEXT    NOT NULL,
                confidence         REAL    NOT NULL,
                recommended_practice TEXT  NOT NULL
            )
        """)


def log_entry(
    entry_text: str,
    predicted_mood: str,
    confidence: float,
    recommended_practice: str,
) -> int:
    """Insert one journal entry and return its new row id."""
    ts = datetime.now(timezone.utc).isoformat(sep=" ", timespec="seconds")
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO journal_log
                (timestamp, entry_text, predicted_mood, confidence, recommended_practice)
            VALUES (?, ?, ?, ?, ?)
            """,
            (ts, entry_text, predicted_mood, round(confidence, 4), recommended_practice),
        )
        return cur.lastrowid


def mood_trends() -> List[dict]:
    """Return total entry count grouped by mood."""
    with _connect() as conn:
        rows = conn.execute("""
            SELECT predicted_mood AS mood,
                   COUNT(*)       AS total_entries,
                   ROUND(AVG(confidence), 3) AS avg_confidence
            FROM   journal_log
            GROUP  BY predicted_mood
            ORDER  BY total_entries DESC
        """).fetchall()
    return [dict(r) for r in rows]


def mood_trends_by_day() -> List[dict]:
    """Return entry count grouped by date and mood — tracks journey over time."""
    with _connect() as conn:
        rows = conn.execute("""
            SELECT DATE(timestamp) AS day,
                   predicted_mood  AS mood,
                   COUNT(*)        AS entries
            FROM   journal_log
            GROUP  BY DATE(timestamp), predicted_mood
            ORDER  BY day DESC, entries DESC
        """).fetchall()
    return [dict(r) for r in rows]


if __name__ == "__main__":
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    init_db()

    # Seed a few test entries
    samples = [
        ("I feel tense about my deadline tomorrow.",       "anxious",  0.91, "4-7-8 Breathing"),
        ("Had a wonderful day with old friends.",           "joyful",   0.88, "Savouring Journal"),
        ("Everything is piling up and I can't breathe.",   "stressed", 0.85, "Physiological Sigh"),
        ("I'm proud of what I built and feel at peace.",   "calm",     0.79, "Mindful Tea / Coffee Ritual"),
        ("I miss people. The silence is heavy tonight.",   "lonely",   0.82, "Reach-Out Challenge"),
    ]
    for text, mood, conf, rec in samples:
        row_id = log_entry(text, mood, conf, rec)
        print(f"Logged id={row_id}: [{mood}]")

    print("\n── Mood trends (overall) ──────────────────────────────")
    for row in mood_trends():
        print(row)

    print("\n── Mood trends (by day) ───────────────────────────────")
    for row in mood_trends_by_day():
        print(row)
