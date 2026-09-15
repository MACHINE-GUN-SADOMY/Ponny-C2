"""
repositories/user_repository.py
Direct access to the 'users' table in SQLite.
"""

from database.database_manager import db_manager
from models.user import User


class UserRepository:

    def save(self, user: User) -> int:
        """Saves a user and returns their generated ID."""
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
        """Returns all saved users."""
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users ORDER BY created_at ASC")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_user(r) for r in rows]

    def find_by_id(self, user_id: int) -> User:
        """Searches for a user by ID."""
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
        cursor.execute("SELECT * FROM users WHERE username = ? AND deleted = 0 AND active = 1", (username,))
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

    def update_plan(self, user_id: int, max_time: int = None, cooldown: int = None, max_conn: int = None, active: bool = None, **kwargs) -> bool:
        """Updates plan variables for a user."""
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        if max_time is not None:
            updates.append("max_time = ?")
            params.append(max_time)
        if cooldown is not None:
            updates.append("cooldown = ?")
            params.append(cooldown)
        if max_conn is not None:
            updates.append("max_conn = ?")
            params.append(max_conn)
        if active is not None:
            updates.append("active = ?")
            params.append(1 if active else 0)
        if 'password_hash' in kwargs:
            updates.append("password_hash = ?")
            params.append(kwargs['password_hash'])
        if 'username' in kwargs:
            updates.append("username = ?")
            params.append(kwargs['username'])
            
        if not updates:
            conn.close()
            return False

        params.append(user_id)
        query = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(query, tuple(params))
        
        updated = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return updated

    def delete_user(self, user_id: int) -> bool:
        """Logical delete."""
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET deleted = 1 WHERE id = ?", (user_id,))
        updated = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return updated

    def _row_to_user(self, row) -> User:
        r = dict(row)
        return User(
            username=r["username"],
            password_hash=r["password_hash"],
            role=r["role"],
            user_id=r["id"],
            created_at=r["created_at"],
            deleted=r.get("deleted", False),
            active=r.get("active", True),
            max_time=r.get("max_time", 60),
            cooldown=r.get("cooldown", 120),
            max_conn=r.get("max_conn", 1)
        )
