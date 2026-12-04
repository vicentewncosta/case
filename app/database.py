import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4

DB_PATH = Path(__file__).resolve().parent.parent / "payments.sqlite3"

def init_db():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id TEXT NOT NULL PRIMARY KEY,
                amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
                status TEXT NOT NULL,
                provider_id TEXT,
                pix_code TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.commit()

def insert_payment(amount_cents: int):
    payment_id = str(uuid4())
    status = "processing"

    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.execute(
            "INSERT INTO payments (id, amount_cents, status) VALUES (?, ?, ?)",
            (payment_id, amount_cents, status)
        )
        connection.commit()
    return {"id": payment_id, "amount_cents": amount_cents, "status": status}

def get_payment(payment_id: str):
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            "SELECT id, amount_cents, status, provider_id FROM payments WHERE id = ?",
            (payment_id,),
        ).fetchone()
    return dict(row) if row is not None else None

def record_gateway_result(payment_id: str, provider_id: str | None, status: str):
    with closing(sqlite3.connect(DB_PATH)) as connection: 
        connection.execute(
            "UPDATE payments SET provider_id = ?, status = ? WHERE id = ?",
            (provider_id, status.lower(), payment_id),
        )
        connection.commit()