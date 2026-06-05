# Archivo legacy no utilizado en el flujo actual. Usa 'url' (concepto obsoleto).
class RequestLog:
    def __init__(self, method: str, url: str, status_code: int = None, response_body: str = "", log_id: int = None):
        self.id = log_id
        self.method = method      # GET | POST
        self.url = url
        self.status_code = status_code
        self.response_body = response_body

    def __str__(self):
        return f"[HTTP LOG] {self.method} {self.url} -> {self.status_code}"
