"""
database/database_manager.py
Manages the connection and initialization of the local SQLite database.
Equivalent to H2 in Java: embedded, no external server.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "cnc_data.db")


class DatabaseManager:
    """Manages SQLite connection and table creation."""

    def __init__(self):
        self.db_path = os.path.abspath(DB_PATH)

    def get_connection(self):
        """Returns an active SQLite connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self):
        """Creates all tables if they do not exist."""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Console users
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                deleted BOOLEAN DEFAULT 0,
                active BOOLEAN DEFAULT 1,
                max_time INTEGER DEFAULT 60,
                cooldown INTEGER DEFAULT 120,
                max_conn INTEGER DEFAULT 1
            )
        """)

        # Predefined internal console commands
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS commands (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                command_text TEXT NOT NULL
            )
        """)

        # System action logs
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT NOT NULL,
                target TEXT,
                status TEXT DEFAULT 'ok',
                message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Authorized test actions (attacks)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attacks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name_method TEXT NOT NULL,
                target TEXT NOT NULL,
                port INTEGER,
                time INTEGER,
                layer TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Ongoing actions
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ongoing (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                attack_id INTEGER,
                name_method TEXT NOT NULL,
                target TEXT NOT NULL,
                port INTEGER,
                time INTEGER,
                layer TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        self._ensure_column(cursor, "users", "password_hash", "TEXT")
        self._ensure_column(cursor, "users", "role", "TEXT NOT NULL DEFAULT 'user'")
        self._ensure_column(cursor, "users", "created_at", "TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
        self._ensure_column(cursor, "users", "deleted", "BOOLEAN DEFAULT 0")
        self._ensure_column(cursor, "users", "active", "BOOLEAN DEFAULT 1")
        self._ensure_column(cursor, "users", "max_time", "INTEGER DEFAULT 60")
        self._ensure_column(cursor, "users", "cooldown", "INTEGER DEFAULT 120")
        self._ensure_column(cursor, "users", "max_conn", "INTEGER DEFAULT 1")

        self._ensure_column(cursor, "ongoing", "attack_id", "INTEGER")
        self._ensure_column(cursor, "ongoing", "name_method", "TEXT")
        self._ensure_column(cursor, "ongoing", "target", "TEXT")
        self._ensure_column(cursor, "ongoing", "port", "INTEGER")
        self._ensure_column(cursor, "ongoing", "time", "INTEGER")
        self._ensure_column(cursor, "ongoing", "layer", "TEXT")
        self._ensure_column(cursor, "ongoing", "created_at", "TIMESTAMP DEFAULT CURRENT_TIMESTAMP")

        conn.commit()
        conn.close()
        print("[DB] Database initialized correctly.")

    def _ensure_column(self, cursor, table_name: str, column_name: str, definition: str):
        """Adds missing columns for installations created with previous versions."""
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = {row["name"] for row in cursor.fetchall()}
        if column_name not in columns:
            cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {definition}")


# Reusable global instance
db_manager = DatabaseManager()
