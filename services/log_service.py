"""Consulta el historial de logs. El display lo maneja la vista."""

from repositories.log_repository import LogRepository


class LogService:
    def __init__(self):
        self._repo = LogRepository()

    def get_logs(self, current_user) -> list:
        return self._repo.find_visible_for_user(current_user)
