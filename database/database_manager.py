"""
database/database_manager.py
Maneja la conexión e inicialización de la base de datos SQLite local.
Equivalente a H2 en Java: embebida, sin servidor externo.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "cnc_data.db")


class DatabaseManager:
    """Gestiona la conexión a SQLite y la creación de tablas."""

    def __init__(self):
        self.db_path = os.path.abspath(DB_PATH)

    def get_connection(self):
        """Retorna una conexión activa a SQLite."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self):
        """Crea todas las tablas si no existen."""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Usuarios de consola
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Comandos internos de consola predefinidos
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS commands (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                command_text TEXT NOT NULL
            )
        """)

        # Logs de acciones del sistema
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

        # Acciones de prueba autorizadas (attacks)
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

        # Acciones en curso (ongoing)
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

        self._ensure_column(cursor, "ongoing", "attack_id", "INTEGER")
        self._ensure_column(cursor, "ongoing", "name_method", "TEXT")
        self._ensure_column(cursor, "ongoing", "target", "TEXT")
        self._ensure_column(cursor, "ongoing", "port", "INTEGER")
        self._ensure_column(cursor, "ongoing", "time", "INTEGER")
        self._ensure_column(cursor, "ongoing", "layer", "TEXT")
        self._ensure_column(cursor, "ongoing", "created_at", "TIMESTAMP DEFAULT CURRENT_TIMESTAMP")

        conn.commit()
        conn.close()
        print("[DB] Base de datos inicializada correctamente.")

    def _ensure_column(self, cursor, table_name: str, column_name: str, definition: str):
        """Agrega columnas faltantes para instalaciones creadas con versiones previas."""
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = {row["name"] for row in cursor.fetchall()}
        if column_name not in columns:
            cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {definition}")


# Instancia global reutilizable
db_manager = DatabaseManager()
