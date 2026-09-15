# Legacy file not used in the current flow.
"""
services/command_service.py
Manages the registration and querying of predefined SSH commands (legacy).
"""

from models.command import Command
from repositories.command_repository import CommandRepository


class CommandService:
    def __init__(self):
        self._repo = CommandRepository()
        self._seed_defaults()

    def _seed_defaults(self):
        """Inserts default commands if the table is empty."""
        existing = self._repo.find_all()
        if not existing:
            defaults = [
                Command("whoami",    "whoami",          "Current server user"),
                Command("uptime",    "uptime",           "Server uptime"),
                Command("diskspace", "df -h",            "Disk space"),
                Command("memory",   "free -m",          "RAM memory usage"),
                Command("listdir",  "ls -la",           "List current directory"),
                Command("procesos", "ps aux --no-header | head -10", "First 10 processes"),
            ]
            for cmd in defaults:
                self._repo.save(cmd)

    def list_commands(self) -> list:
        return self._repo.find_all()

    def get_command(self, name: str) -> Command:
        return self._repo.find_by_name(name)

    def add_command(self, name: str, command_text: str, description: str = "") -> Command:
        cmd = Command(name=name, command_text=command_text, description=description)
        cmd_id = self._repo.save(cmd)
        cmd.id = cmd_id
        return cmd

    def remove_command(self, name: str):
        self._repo.delete_by_name(name)
