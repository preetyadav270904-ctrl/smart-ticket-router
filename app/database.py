import os
import sqlite3
import uuid
from datetime import datetime
from app.config import settings

# Ensure data directory exists
os.makedirs(os.path.dirname(settings.DATABASE_URL.replace("sqlite:///", "")), exist_ok=True)
DB_PATH = settings.DATABASE_URL.replace("sqlite:///", "")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Creates the tickets table on app startup if it does not exist."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS tickets (
                                                              ticket_id TEXT PRIMARY KEY,
                                                              customer_id TEXT NOT NULL,
                                                              subject TEXT NOT NULL,
                                                              category TEXT NOT NULL,
                                                              urgency TEXT NOT NULL,
                                                              confidence_score REAL NOT NULL,
                                                              reasoning TEXT,
                                                              processing_time_ms REAL NOT NULL,
                                                              auto_reply_draft TEXT,
                                                              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                       )
                       """)
        conn.commit()


def save_ticket(customer_id: str, subject: str, classification, processing_time_ms: float) -> str:
    """Inserts processed classification record into SQLite."""
    ticket_id = f"TCK-{uuid.uuid4().hex[:8].upper()}"
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
                       INSERT INTO tickets (
                           ticket_id, customer_id, subject, category, urgency,
                           confidence_score, reasoning, processing_time_ms, auto_reply_draft
                       ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                       """, (
                           ticket_id,
                           customer_id,
                           subject,
                           classification.category.value,
                           classification.urgency.value,
                           classification.confidence_score,
                           classification.reasoning,
                           processing_time_ms,
                           classification.auto_reply_draft
                       ))
        conn.commit()
    return ticket_id
