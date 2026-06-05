# Archivo legacy no utilizado en el flujo actual.
"""
repositories/request_repository.py
Alias de conveniencia para request_logs — delega en LogRepository (legacy).
"""

from repositories.log_repository import LogRepository
from models.request_log import RequestLog


class RequestRepository:
    def __init__(self):
        self._log_repo = LogRepository()

    def save(self, log: RequestLog) -> int:
        return self._log_repo.save_request_log(log)

    def find_all(self) -> list:
        return self._log_repo.find_all_request_logs()
