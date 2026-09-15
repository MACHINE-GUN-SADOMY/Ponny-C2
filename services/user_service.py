"""Manages registration, login, and user queries."""

import hashlib
import os

from models.user import User
from repositories.user_repository import UserRepository


class UserService:
    def __init__(self):
        self._repo = UserRepository()

    def register(self, username: str, password: str) -> User:
        if self._repo.find_by_username(username):
            raise ValueError("The user already exists.")

        role = "admin" if self._repo.count() == 0 else "user"
        user = User(username=username, password_hash=self._hash_password(password), role=role)
        user_id = self._repo.save(user)
        user.id = user_id
        return user

    def login(self, username: str, password: str) -> User | None:
        user = self._repo.find_by_username(username)
        if not user:
            return None
        if not self._verify_password(password, user.password_hash):
            return None
        return user

    def list_users(self) -> list:
        """Returns all registered users."""
        return self._repo.find_all()

    def get_user(self, user_id: int) -> User:
        return self._repo.find_by_id(user_id)

    def get_by_username(self, username: str):
        """Searches for user by username without validating password (internal/SSH use)."""
        return self._repo.find_by_username(username)

    def _hash_password(self, password: str) -> str:
        salt = os.urandom(16)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100000)
        return salt.hex() + ":" + dk.hex()

    def _verify_password(self, password: str, password_hash: str) -> bool:
        try:
            salt_hex, dk_hex = password_hash.split(":")
        except ValueError:
            return False
        salt = bytes.fromhex(salt_hex)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100000)
        return dk.hex() == dk_hex
