# backend/db.py
import sqlite3
import logging
from backend.config import settings

# Set up logging
logger = logging.getLogger(__name__)

def init_db():
    """Initialize the SQLite DB and create the subscribers table if not exists."""
    try:
        with sqlite3.connect(settings.DB_PATH, check_same_thread=False) as conn:
            cur = conn.cursor()
            cur.execute(
                '''
                CREATE TABLE IF NOT EXISTS subscribers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    phone TEXT UNIQUE,
                    channel TEXT,
                    language TEXT DEFAULT 'en'
                )
                '''
            )
            conn.commit()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing DB: {e}")


def add_subscriber(phone: str, channel: str = 'whatsapp', language: str = 'en'):
    """Add a new subscriber if not already present."""
    try:
        with sqlite3.connect(settings.DB_PATH) as conn:
            cur = conn.cursor()
            cur.execute(
                '''
                INSERT OR IGNORE INTO subscribers (phone, channel, language)
                VALUES (?, ?, ?)
                ''',
                (phone, channel, language)
            )
            conn.commit()
        logger.info(f"Subscriber added: {phone} ({channel}, {language})")
    except Exception as e:
        logger.error(f"Error adding subscriber {phone}: {e}")


def list_subscribers():
    """Return all subscribers in the DB."""
    try:
        with sqlite3.connect(settings.DB_PATH) as conn:
            cur = conn.cursor()
            cur.execute('SELECT phone, channel, language FROM subscribers')
            rows = cur.fetchall()
        logger.info(f"Fetched {len(rows)} subscribers")
        return rows
    except Exception as e:
        logger.error(f"Error listing subscribers: {e}")
        return []
