import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "payments.sqlite3"

def init_db():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id TEXT NOT NULL PRIMARY KEY,
                amout_cents INTEGER NOT NULL CHECK (amout_cents > 0),
                status TEXT NOT NULL,
                provider_id TEXT,
                pix_code TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.commit()