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
        help="Start custom SSH server (authenticates against SQLite)"
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="SSH server host (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=2222,
        help="SSH server port (default: 2222)"
    )
    args = parser.parse_args()

    db_manager.initialize()

    if args.ssh_server:
        from server.cnc_ssh_server import CNCSSHServer
        CNCSSHServer(host=args.host, port=args.port).start()
        return

    menu = MenuView()
    menu.run()


if __name__ == "__main__":
    main()
