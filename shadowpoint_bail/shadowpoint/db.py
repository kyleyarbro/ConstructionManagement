"""Database connection and schema management for ShadowPoint."""

from __future__ import annotations

import sqlite3
from pathlib import Path

DB_FILENAME = "shadowpoint.db"


def get_db_path() -> Path:
    """Return the full path to the SQLite database file."""
    project_root = Path(__file__).resolve().parents[1]
    return project_root / DB_FILENAME


def get_connection() -> sqlite3.Connection:
    """Create a SQLite connection configured for dictionary-style row access."""
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database() -> None:
    """Create tables if they do not already exist."""
    with get_connection() as conn:
        conn.executescript(
            """
            PRAGMA foreign_keys = ON;

            CREATE TABLE IF NOT EXISTS active_bonds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                defendant_full_name TEXT NOT NULL,
                dob TEXT NOT NULL,
                ssn_last_four TEXT NOT NULL,
                phone TEXT NOT NULL,
                address TEXT NOT NULL,
                employer TEXT,
                charges TEXT NOT NULL,
                county TEXT NOT NULL,
                bond_amount REAL NOT NULL,
                premium REAL NOT NULL,
                amount_paid REAL NOT NULL DEFAULT 0,
                indemnitor_name TEXT NOT NULL,
                indemnitor_phone TEXT NOT NULL,
                court_date TEXT NOT NULL,
                status TEXT NOT NULL,
                notes TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS recovery_cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bond_id INTEGER,
                defendant_full_name TEXT NOT NULL,
                dob TEXT,
                ssn_last_four TEXT,
                phone TEXT,
                county TEXT,
                bond_amount REAL,
                indemnitor_name TEXT,
                indemnitor_phone TEXT,
                last_known_address TEXT NOT NULL,
                employer TEXT,
                vehicle TEXT,
                associates TEXT,
                social_links TEXT,
                recovery_status TEXT NOT NULL,
                risk_notes TEXT,
                notes TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (bond_id) REFERENCES active_bonds(id) ON DELETE SET NULL
            );
            """
        )


def touch_updated_at(conn: sqlite3.Connection, table_name: str, record_id: int) -> None:
    """Update the `updated_at` timestamp on a record."""
    conn.execute(
        f"UPDATE {table_name} SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (record_id,),
    )
