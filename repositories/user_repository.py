"""
repositories/user_repository.py
Acceso directo a la tabla 'users' en SQLite.
"""

from database.database_manager import db_manager
from models.user import User


class UserRepository:

    def save(self, user: User) -> int:
        """Guarda un usuario y retorna su ID generado."""
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (user.username, user.password_hash, user.role)
        )
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return user_id

    def find_all(self) -> list:
        """Retorna todos los usuarios guardados."""
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users ORDER BY created_at ASC")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_user(r) for r in rows]

    def find_by_id(self, user_id: int) -> User:
        """Busca un usuario por ID."""
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return self._row_to_user(row)
        return None

    def find_by_username(self, username: str) -> User:
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return self._row_to_user(row)
        return None

    def count(self) -> int:
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) AS total FROM users")
        row = cursor.fetchone()
        conn.close()
        return row["total"]

    def _row_to_user(self, row) -> User:
        return User(
            username=row["username"],
            password_hash=row["password_hash"],
            role=row["role"],
            user_id=row["id"],
            created_at=row["created_at"]
        )
