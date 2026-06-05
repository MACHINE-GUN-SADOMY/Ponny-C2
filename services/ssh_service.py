"""
services/ssh_service.py
Backend SSH para métodos type="ssh".

Modelo de autenticación en dos capas:
  Capa 1 — SQLite (CNC):
    El usuario que ejecuta .ssh debe existir en la tabla users del CNC.
    Esto se valida en menu_view ANTES de llamar a este servicio.
    SQLite decide quién puede intentar un probe SSH desde el CNC.

  Capa 2 — OpenSSH del servidor destino:
    Paramiko intenta conectar a target:port con las credenciales ingresadas.
    El servidor SSH del sistema operativo destino decide si acepta o rechaza.
    SQLite no controla la autenticación del servidor remoto.

Si el usuario existe en SQLite pero el servidor remoto lo rechaza
→ "Usuario autorizado en DB, pero rechazado por el servidor SSH destino."
"""

import paramiko
from models.attack import Attack
from models.methods import Method


class SSHService:

    def execute_attack(self, method: Method, attack: Attack, credentials: dict = None) -> dict:
        username = credentials.get("username") or "probe" if credentials else "probe"
        password = credentials.get("password", "") if credentials else ""

        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            client.connect(
                hostname=attack.target,
                port=attack.port,
                username=username,
                password=password,
                timeout=attack.time or 10,
                allow_agent=False,
                look_for_keys=False
            )
            client.close()
            print(f"[SSH] {attack.target}:{attack.port} -> connected")
            return {"status": "completed", "message": "ssh_connected"}

        except paramiko.AuthenticationException:
            # El servidor SSH respondió pero rechazó las credenciales.
            # El usuario estaba autorizado en DB; el rechazo es del servidor remoto.
            msg = "Usuario autorizado en DB, pero rechazado por el servidor SSH destino."
            print(f"[SSH] {attack.target}:{attack.port} -> {msg}")
            return {"status": "error", "message": "auth_rejected_by_target"}

        except paramiko.SSHException:
            print(f"[SSH] {attack.target}:{attack.port} -> ssh_error")
            return {"status": "error", "message": "ssh_error"}

        except OSError:
            print(f"[SSH] {attack.target}:{attack.port} -> unreachable")
            return {"status": "error", "message": "unreachable"}

        except Exception:
            print(f"[SSH] {attack.target}:{attack.port} -> error")
            return {"status": "error", "message": "error"}

        finally:
            client.close()
