class Online:
    def __init__(self, host: str, port: int, is_online: bool, message: str = ""):
        self.host = host
        self.port = port
        self.is_online = is_online
        self.message = message

    def __str__(self):
        estado = "ONLINE" if self.is_online else "OFFLINE"
        return f"[{estado}] {self.host}:{self.port} - {self.message}"
