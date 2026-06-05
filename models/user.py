class User:
    VALID_ROLES = {"admin", "user"}

    def __init__(
        self,
        username: str,
        password_hash: str,
        role: str = "user",
        user_id: int = None,
        created_at: str = None
    ):
        self.id = user_id
        self.username = username
        self.password_hash = password_hash
        self.role = role if role in self.VALID_ROLES else "user"
        self.created_at = created_at

    def is_admin(self) -> bool:
        return self.role == "admin"

    def __str__(self):
        return f"User(id={self.id}, username={self.username}, role={self.role})"
