from database.database_manager import db_manager
from models.attack import Attack


class AttackRepository:

    def save(self, attack: Attack) -> int:
        """Saves an attack and returns its generated ID."""
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO attacks
               (user_id, name_method, target, port, time, layer, status)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                attack.user_id,
                attack.name_method,
                attack.target,
                attack.port,
                attack.time,
                attack.layer,
                attack.status
            )
        )
        conn.commit()
        attack_id = cursor.lastrowid
        conn.close()
        return attack_id

    def find_all(self) -> list:
        """Returns all saved attacks."""
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM attacks ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_attack(r) for r in rows]

    def find_by_user(self, user_id: int) -> list:
        """Returns attacks of a specific user."""
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM attacks WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_attack(r) for r in rows]

    def get_last_attack(self, user_id: int) -> Attack:
        """Returns the most recent attack of a specific user."""
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM attacks WHERE user_id = ? ORDER BY created_at DESC LIMIT 1",
            (user_id,)
        )
        row = cursor.fetchone()
        conn.close()
        if row:
            return self._row_to_attack(row)
        return None

    def update_status(self, attack_id: int, status: str):
        """Updates the status of an attack."""
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE attacks SET status = ? WHERE id = ?",
            (status, attack_id)
        )
        conn.commit()
        conn.close()

    def _row_to_attack(self, row) -> Attack:
        return Attack(
            name_method=row["name_method"],
            target=row["target"],
            port=row["port"],
            time=row["time"],
            layer=row["layer"],
            status=row["status"],
            user_id=row["user_id"],
            attack_id=row["id"],
            created_at=row["created_at"]
        )
