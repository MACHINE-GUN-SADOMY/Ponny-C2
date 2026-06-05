class Ongoing:
    def __init__(
        self,
        user_id: int,
        attack_id: int,
        name_method: str,
        target: str,
        port: int,
        time: int,
        layer: str,
        status: str = "pending",
        ongoing_id: int = None,
        created_at: str = None
    ):
        self.id = ongoing_id
        self.user_id = user_id
        self.attack_id = attack_id
        self.name_method = name_method
        self.target = target
        self.port = port
        self.time = time
        self.layer = layer
        self.status = status
        self.created_at = created_at

    def __str__(self):
        return (
            f"[ONGOING id={self.id}] attack_id={self.attack_id} "
            f"method={self.name_method} target={self.target}:{self.port} "
            f"layer={self.layer} time={self.time}s status={self.status}"
        )
