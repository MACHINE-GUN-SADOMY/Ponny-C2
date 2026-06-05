# Archivo legacy no utilizado en el flujo actual.
"""
repositories/command_repository.py
Acceso directo a la tabla 'commands' en SQLite (legacy SSH commands).
"""

from database.database_manager import db_manager
from models.command import Command


class CommandRepository:

    def save(self, command: Command) -> int:
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO commands (name, description, command_text) VALUES (?, ?, ?)",
            (command.name, command.description, command.command_text)
        )
        conn.commit()
        cmd_id = cursor.lastrowid
        conn.close()
        return cmd_id

    def find_all(self) -> list:
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM commands")
        rows = cursor.fetchall()
        conn.close()
        return [Command(r["name"], r["command_text"], r["description"], r["id"]) for r in rows]

    def find_by_name(self, name: str) -> Command:
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM commands WHERE name = ?", (name,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return Command(row["name"], row["command_text"], row["description"], row["id"])
        return None

    def delete_by_name(self, name: str):
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM commands WHERE name = ?", (name,))
        conn.commit()
        conn.close()
