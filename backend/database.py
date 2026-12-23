import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "jobs.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # rows behave like dictionaries
    return conn


def create_table():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            applied_on TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Applied'
        )
    """)
    conn.commit()
    conn.close()
