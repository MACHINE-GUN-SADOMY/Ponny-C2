# Archivo legacy no utilizado en el flujo actual.
class SSHLog:
    def __init__(self, command: str, output: str, status: str = "ok", user_id: int = None, log_id: int = None):
        self.id = log_id
        self.user_id = user_id
        self.command = command
        self.output = output
        self.status = status  # "ok" | "error"

    def __str__(self):
        return f"[SSH LOG] cmd='{self.command}' status={self.status}"
