import sys
import os
import argparse

sys.path.insert(0, os.path.dirname(__file__))

from database.database_manager import db_manager
from views.menu_view import MenuView


def main():
    parser = argparse.ArgumentParser(description="Ponny C2")
    parser.add_argument(
        "--ssh-server",
        action="store_true",
        help="Iniciar servidor SSH propio (autentica contra SQLite)"
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host del servidor SSH (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=2222,
        help="Puerto del servidor SSH (default: 2222)"
    )
    parser.add_argument(
        "--ssh-user",
        dest="ssh_user",
        default=None,
        metavar="USERNAME",
        help="Autologin con este username (uso con ForceCommand de OpenSSH)"
    )
    args = parser.parse_args()

    db_manager.initialize()
    _seed_default_admin()

    # ── Modo servidor SSH propio ──────────────────────────────────────────────
    if args.ssh_server:
        from server.cnc_ssh_server import CNCSSHServer
        CNCSSHServer(host=args.host, port=args.port).start()
        return

    # ── Modo local ────────────────────────────────────────────────────────────
    menu = MenuView()

    if args.ssh_user:
        _auto_login_ssh(menu, args.ssh_user)

    menu.run()


def _seed_default_admin():
    from services.user_service import UserService
    UserService().seed_admin("admin", "admin1")


def _auto_login_ssh(menu: MenuView, ssh_username: str):
    """Autologin para modo ForceCommand de OpenSSH. No valida password."""
    from services.user_service import UserService
    user = UserService().get_by_username(ssh_username)
    if not user:
        print(f"  [ERROR] Usuario SSH '{ssh_username}' no autorizado en la DB.")
        print(f"  [INFO]  Registra el usuario desde el CNC con un admin.")
        sys.exit(1)
    menu.set_current_user(user)
    print(f"  [INFO]  Autologin SSH: '{user.username}' [{user.role}]")


if __name__ == "__main__":
    main()
