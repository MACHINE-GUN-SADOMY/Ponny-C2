"""
services/ssh_service.py
SSH backend for methods type="ssh".

Two-layer authentication model:
  Layer 1 — SQLite (CNC):
    The user executing .ssh must exist in the CNC users table.
    This is validated in menu_view BEFORE calling this service.
    SQLite decides who can attempt an SSH probe from the CNC.

  Layer 2 — Target server OpenSSH:
    Paramiko attempts to connect to target:port with the entered credentials.
    The target OS SSH server decides whether to accept or reject.
    SQLite does not control remote server authentication.

If the user exists in SQLite but the remote server rejects them
→ "User authorized in DB, but rejected by the target SSH server."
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
            # The SSH server responded but rejected the credentials.
            # The user was authorized in the DB; the rejection is from the remote server.
            msg = "User authorized in DB, but rejected by the target SSH server."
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
