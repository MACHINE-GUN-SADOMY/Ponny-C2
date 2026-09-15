class Attack:
    def __init__(
        self,
        name_method: str,
        target: str,
        port: int,
        time: int,
        layer: str,
        status: str = "pending",
        user_id: int = None,
        attack_id: int = None,
        created_at: str = None
    ):
        self.id = attack_id
        self.user_id = user_id
        self.name_method = name_method
        self.target = target
        self.port = port
        self.time = time
        self.layer = layer
        self.status = status    # "pending" | "running" | "completed" | "error"
        self.created_at = created_at

    def __str__(self):
        return (
            f"[ATTACK id={self.id}] method={self.name_method} | "
            f"target={self.target}:{self.port} | layer={self.layer} | "
            f"time={self.time}s | status={self.status}"
        )
