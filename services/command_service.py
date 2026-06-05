# Archivo legacy no utilizado en el flujo actual.
"""
services/command_service.py
Maneja el registro y consulta de comandos SSH predefinidos (legacy).
"""

from models.command import Command
from repositories.command_repository import CommandRepository


class CommandService:
    def __init__(self):
        self._repo = CommandRepository()
        self._seed_defaults()

    def _seed_defaults(self):
        """Inserta comandos por defecto si la tabla está vacía."""
        existing = self._repo.find_all()
        if not existing:
            defaults = [
                Command("whoami",    "whoami",          "Usuario actual del servidor"),
                Command("uptime",    "uptime",           "Tiempo encendido del servidor"),
                Command("diskspace", "df -h",            "Espacio en disco"),
                Command("memory",   "free -m",          "Uso de memoria RAM"),
                Command("listdir",  "ls -la",           "Listar directorio actual"),
                Command("procesos", "ps aux --no-header | head -10", "Primeros 10 procesos"),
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
