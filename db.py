"""
db.py - SQLite storage layer
Stores seen listings to avoid duplicate Telegram alerts.
"""

import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "rentals.db")

# Values of listings.alerted
NOT_ALERTED = 0
ALERTED = 1
ALERT_PENDING = 2  # worth an alert, but Telegram hasn't accepted it yet


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist."""
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS listings (
            id          TEXT PRIMARY KEY,
            title       TEXT,
            price       INTEGER,
            location    TEXT,
            description TEXT,
            url         TEXT,
            image_url   TEXT,
            score       INTEGER,
            alerted     INTEGER DEFAULT 0,
            seen_at     TEXT
        )
    """)
    # Problems the user has already been told about, so each is reported once
    conn.execute("CREATE TABLE IF NOT EXISTS warnings (name TEXT PRIMARY KEY)")
    conn.commit()
    conn.close()


def is_seen(listing_id: str) -> bool:
    """Return True if we've already stored this listing."""
    conn = get_connection()
    row = conn.execute(
        "SELECT id FROM listings WHERE id = ?", (listing_id,)
    ).fetchone()
    conn.close()
    return row is not None


def save_listing(listing: dict, alerted: int = NOT_ALERTED):
    """Insert a new listing. Ignore if already exists."""
    conn = get_connection()
    conn.execute("""
        INSERT OR IGNORE INTO listings
            (id, title, price, location, description, url, image_url, score, alerted, seen_at)
        VALUES
            (:id, :title, :price, :location, :description, :url, :image_url, :score, :alerted, :seen_at)
    """, {**listing, "alerted": alerted, "seen_at": datetime.now().isoformat()})
    conn.commit()
    conn.close()


def mark_alerted(listing_id: str):
    """Mark that we've sent a Telegram alert for this listing."""
    conn = get_connection()
    conn.execute(
        "UPDATE listings SET alerted = 1 WHERE id = ?", (listing_id,)
    )
    conn.commit()
    conn.close()


def get_pending_alerts(max_age_days: int = 3) -> list:
    """Listings whose alert failed to send. Older ones are dropped as stale."""
    cutoff = (datetime.now() - timedelta(days=max_age_days)).isoformat()
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM listings WHERE alerted = ? AND seen_at >= ? ORDER BY seen_at",
        (ALERT_PENDING, cutoff),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def is_warned(name: str) -> bool:
    """Return True if the user has already been told about this problem."""
    conn = get_connection()
    row = conn.execute("SELECT 1 FROM warnings WHERE name = ?", (name,)).fetchone()
    conn.close()
    return row is not None


def set_warned(name: str, warned: bool):
    """Record that a problem was reported, or clear it once it's fixed."""
    conn = get_connection()
    if warned:
        conn.execute("INSERT OR IGNORE INTO warnings (name) VALUES (?)", (name,))
    else:
        conn.execute("DELETE FROM warnings WHERE name = ?", (name,))
    conn.commit()
    conn.close()


def get_recent_listings(limit: int = 20) -> list:
    """Fetch recently seen listings, for debugging."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM listings ORDER BY seen_at DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
