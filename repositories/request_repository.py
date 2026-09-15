# Legacy file not used in the current flow.
"""
repositories/request_repository.py
Convenience alias for request_logs — delegates to LogRepository (legacy).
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
