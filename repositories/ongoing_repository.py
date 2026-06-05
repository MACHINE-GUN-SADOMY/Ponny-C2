"""
repositories/ongoing_repository.py
Acceso directo a la tabla 'ongoing' en SQLite.
Registra acciones en curso asociadas a un user_id.
"""

from database.database_manager import db_manager
from models.ongoing import Ongoing


class OngoingRepository:

    def save(self, ongoing: Ongoing) -> int:
        """Guarda una acción en curso y retorna su ID."""
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO ongoing
               (user_id, attack_id, name_method, target, port, time, layer, status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                ongoing.user_id,
                ongoing.attack_id,
                ongoing.name_method,
                ongoing.target,
                ongoing.port,
                ongoing.time,
                ongoing.layer,
                ongoing.status
            )
        )
        conn.commit()
        ongoing_id = cursor.lastrowid
        conn.close()
        return ongoing_id

    def find_by_user(self, user_id: int) -> list:
        """Retorna acciones en curso de un usuario."""
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM ongoing WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_ongoing(r) for r in rows]

    def find_all(self) -> list:
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM ongoing ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_ongoing(r) for r in rows]

    def find_visible_for_user(self, current_user) -> list:
        if current_user.is_admin():
            return self.find_all()
        return self.find_by_user(current_user.id)

    def update_status(self, ongoing_id: int, status: str):
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE ongoing SET status = ? WHERE id = ?",
            (status, ongoing_id)
        )
        conn.commit()
        conn.close()

    def _row_to_ongoing(self, row) -> Ongoing:
        return Ongoing(
            user_id=row["user_id"],
            attack_id=row["attack_id"],
            name_method=row["name_method"],
            target=row["target"],
            port=row["port"],
            time=row["time"],
            layer=row["layer"],
            status=row["status"],
            ongoing_id=row["id"],
            created_at=row["created_at"]
        )
