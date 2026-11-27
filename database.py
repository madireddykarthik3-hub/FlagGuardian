
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_NAME = Path(__file__).resolve().parent / "flagguardian.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME, timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                success INTEGER NOT NULL,
                version TEXT NOT NULL,
                latency REAL NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                feature TEXT NOT NULL,
                action TEXT NOT NULL,
                status TEXT NOT NULL,
                details TEXT,
                timestamp TEXT NOT NULL
            )
        """)

        conn.commit()

    finally:
        conn.close()


def save_event(success, version, latency):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO events
            (success, version, latency, timestamp)
            VALUES (?, ?, ?, ?)
        """, (
            int(success),
            version,
            latency,
            datetime.now(timezone.utc).isoformat()
        ))

        conn.commit()

    finally:
        conn.close()


def save_incident(feature, action, status, details):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO incidents
            (feature, action, status, details, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (
            feature,
            action,
            status,
            details,
            datetime.now(timezone.utc).isoformat()
        ))

        conn.commit()

    finally:
        conn.close()


def get_incidents():
    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT * FROM incidents
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print("FlagGuardian database created successfully!")
