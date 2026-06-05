import socket
from models.online import Online


class OnlineService:

    def check(self, host: str, port: int = 22, timeout: int = 5) -> Online:
        try:
            sock = socket.create_connection((host, port), timeout=timeout)
            sock.close()
            return Online(host=host, port=port, is_online=True, message="Puerto accesible.")
        except socket.timeout:
            return Online(host=host, port=port, is_online=False, message="Timeout: sin respuesta.")
        except ConnectionRefusedError:
            return Online(host=host, port=port, is_online=False, message="Conexión rechazada.")
        except Exception as e:
            return Online(host=host, port=port, is_online=False, message=str(e))
