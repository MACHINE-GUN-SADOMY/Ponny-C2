class User:
    VALID_ROLES = {"admin", "user"}

    def __init__(
        self,
        username: str,
        password_hash: str,
        role: str = "user",
        user_id: int = None,
        created_at: str = None,
        deleted: bool = False,
        active: bool = True,
        max_time: int = 60,
        cooldown: int = 120,
        max_conn: int = 1
    ):
        self.id = user_id
        self.username = username
        self.password_hash = password_hash
        self.role = role if role in self.VALID_ROLES else "user"
        self.created_at = created_at
        
        self.deleted = bool(deleted)
        self.active = bool(active)
        self.max_time = max_time
        self.cooldown = cooldown
        self.max_conn = max_conn

    def is_admin(self) -> bool:
        return self.role == "admin"

    def __str__(self):
        return f"User(id={self.id}, username={self.username}, role={self.role}, max_time={self.max_time}, cooldown={self.cooldown})"
