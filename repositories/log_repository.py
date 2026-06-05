from database.database_manager import db_manager
from models.log import Log


class LogRepository:

    def save(self, log: Log) -> int:
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO logs (user_id, action, target, status, message) VALUES (?, ?, ?, ?, ?)",
            (log.user_id, log.action, log.target, log.status, log.message)
        )
        conn.commit()
        log_id = cursor.lastrowid
        conn.close()
        return log_id

    def find_all(self) -> list:
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM logs ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_log(r) for r in rows]

    def find_by_user(self, user_id: int) -> list:
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM logs WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_log(r) for r in rows]

    def find_visible_for_user(self, current_user) -> list:
        if current_user.is_admin():
            return self.find_all()
        return self.find_by_user(current_user.id)

    def _row_to_log(self, row) -> Log:
        return Log(
            user_id=row["user_id"],
            action=row["action"],
            target=row["target"],
            status=row["status"],
            message=row["message"],
            log_id=row["id"],
            created_at=row["created_at"]
        )
