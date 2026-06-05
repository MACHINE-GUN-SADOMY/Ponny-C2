"""
models/log.py
Representa un registro simple de acción en consola.
"""


class Log:
    def __init__(
        self,
        user_id: int,
        action: str,
        target: str = "",
        status: str = "ok",
        message: str = "",
        log_id: int = None,
        created_at: str = None
    ):
        self.id = log_id
        self.user_id = user_id
        self.action = action
        self.target = target
        self.status = status
        self.message = message
        self.created_at = created_at

    def __str__(self):
        return f"[LOG id={self.id}] {self.action} target={self.target} status={self.status}"
