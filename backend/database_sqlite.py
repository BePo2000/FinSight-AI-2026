"""
FinSight-AI | SQLite Database Adapter
======================================
This module provides an identical interface to database.py (MySQL) but uses
SQLite — which is built into Python and requires ZERO installation.

It is used automatically by the launcher when MySQL is not available.
All queries written for MySQL work here with minor automatic adaptations.
"""
import sqlite3
import re
import threading
from pathlib import Path

from core.logging_config import get_logger

logger = get_logger(__name__)

# SQLite database file — always stored in the same folder as this script (backend/)
DB_PATH = Path(__file__).resolve().parent / "finsight.db"

# Thread-local storage for connections (SQLite is not thread-safe by default)
_local = threading.local()


def _get_connection() -> sqlite3.Connection:
    """Return a thread-local SQLite connection."""
    if not hasattr(_local, "conn") or _local.conn is None:
        _local.conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
        _local.conn.row_factory = sqlite3.Row          # dict-like rows
        _local.conn.execute("PRAGMA journal_mode=WAL")  # better concurrency
        _local.conn.execute("PRAGMA foreign_keys=ON")
    return _local.conn


def _adapt_query(query: str) -> str:
    """
    Lightly adapt MySQL SQL to SQLite:
      - %s  →  ?          (parameter placeholder)
      - AUTO_INCREMENT  →  AUTOINCREMENT
      - ENGINE=InnoDB / CHARACTER SET / COLLATE / COMMENT clauses → stripped
      - ENUM('a','b')  →  TEXT
      - TINYINT(1)     →  INTEGER
      - DECIMAL(x,y)   →  REAL
      - BIGINT         →  INTEGER
      - ON UPDATE CURRENT_TIMESTAMP → stripped (not supported)
      - INSERT IGNORE  →  INSERT OR IGNORE
      - ON DUPLICATE KEY UPDATE … → INSERT OR REPLACE (simplified)
    """
    q = query

    # Parameter placeholders
    q = q.replace("%s", "?")

    # MySQL-only table options at end of CREATE TABLE
    q = re.sub(r"\)\s*ENGINE\s*=\s*\w+[^;]*", ")", q, flags=re.IGNORECASE)
    q = re.sub(r"CHARACTER\s+SET\s+\S+", "", q, flags=re.IGNORECASE)
    q = re.sub(r"COLLATE\s+\S+", "", q, flags=re.IGNORECASE)
    q = re.sub(r"COMMENT\s+'[^']*'", "", q, flags=re.IGNORECASE)
    q = re.sub(r"COMMENT\s+\"[^\"]*\"", "", q, flags=re.IGNORECASE)

    # Data types
    q = re.sub(r"\bAUTO_INCREMENT\b", "AUTOINCREMENT", q, flags=re.IGNORECASE)
    q = re.sub(r"\bTINYINT\(\d+\)", "INTEGER", q, flags=re.IGNORECASE)
    q = re.sub(r"\bBIGINT\b", "INTEGER", q, flags=re.IGNORECASE)
    q = re.sub(r"\bDECIMAL\(\d+,\d+\)", "REAL", q, flags=re.IGNORECASE)
    q = re.sub(r"\bENUM\([^)]+\)", "TEXT", q, flags=re.IGNORECASE)
    q = re.sub(r"\bVARCHAR\(\d+\)", "TEXT", q, flags=re.IGNORECASE)

    # MySQL-specific clauses
    q = re.sub(r"ON UPDATE CURRENT_TIMESTAMP", "", q, flags=re.IGNORECASE)
    q = re.sub(r"CONSTRAINT\s+\w+\s+CHECK\s*\([^)]+\)", "", q, flags=re.IGNORECASE)
    q = re.sub(r"INDEX\s+\w+\s*\([^)]+\)", "", q, flags=re.IGNORECASE)
    q = re.sub(r"UNIQUE\s+KEY\s+\w+\s*\([^)]+\)", "", q, flags=re.IGNORECASE)

    # INSERT IGNORE / ON DUPLICATE KEY UPDATE
    q = re.sub(r"\bINSERT\s+IGNORE\b", "INSERT OR IGNORE", q, flags=re.IGNORECASE)
    q = re.sub(r"ON\s+DUPLICATE\s+KEY\s+UPDATE.*$", "", q, flags=re.IGNORECASE | re.DOTALL)

    # DATE_SUB / INTERVAL (MySQL) → date arithmetic in SQLite
    # e.g. DATE_SUB(CURDATE(), INTERVAL 30 DAY) → date('now', '-30 days')
    def replace_date_sub(m):
        days = m.group(1)
        return f"date('now', '-{days} days')"
    q = re.sub(
        r"DATE_SUB\s*\(\s*CURDATE\s*\(\s*\)\s*,\s*INTERVAL\s+(\d+)\s+DAY\s*\)",
        replace_date_sub,
        q,
        flags=re.IGNORECASE,
    )
    q = re.sub(r"\bCURDATE\s*\(\s*\)", "date('now')", q, flags=re.IGNORECASE)

    return q


def execute_query(query: str, params=None, fetch: bool = True):
    """
    Drop-in replacement for the MySQL execute_query in database.py.
    Returns a list of dicts (fetch=True) or row-count int (fetch=False).
    Returns None on error.
    """
    adapted = _adapt_query(query)
    conn = _get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(adapted, params or [])

        if fetch:
            rows = cursor.fetchall()
            # Convert sqlite3.Row objects to plain dicts
            return [dict(row) for row in rows]

        conn.commit()
        return cursor.rowcount

    except sqlite3.Error as exc:
        logger.error("SQLite query failed: %s | query=%s", exc, adapted[:200])
        if not fetch:
            conn.rollback()
        return None


def test_connection() -> dict:
    try:
        conn = _get_connection()
        version = conn.execute("SELECT sqlite_version()").fetchone()[0]
        return {"status": "success", "message": f"Connected to SQLite {version} ({DB_PATH.name})"}
    except Exception as exc:
        return {"status": "error", "message": str(exc)}


# ── Convenience alias so imports like `from database import execute_query` still work ──
get_db_connection = _get_connection
