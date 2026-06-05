"""Maneja registro, login y consulta de usuarios."""

import hashlib

from models.user import User
from repositories.user_repository import UserRepository


class UserService:
    def __init__(self):
        self._repo = UserRepository()

    def register(self, username: str, password: str) -> User:
        if self._repo.find_by_username(username):
            raise ValueError("El usuario ya existe.")

        role = "admin" if self._repo.count() == 0 else "user"
        user = User(username=username, password_hash=self._hash_password(password), role=role)
        user_id = self._repo.save(user)
        user.id = user_id
        return user

    def login(self, username: str, password: str) -> User | None:
        user = self._repo.find_by_username(username)
        if not user:
            return None
        if user.password_hash != self._hash_password(password):
            return None
        return user

    def list_users(self) -> list:
        """Retorna todos los usuarios registrados."""
        return self._repo.find_all()

    def get_user(self, user_id: int) -> User:
        return self._repo.find_by_id(user_id)

    def get_by_username(self, username: str):
        """Busca usuario por username sin validar contraseña (uso interno/SSH)."""
        return self._repo.find_by_username(username)

    def seed_admin(self, username: str, password: str) -> None:
        """Crea el usuario admin por defecto si no existe."""
        if not self._repo.find_by_username(username):
            user = User(
                username=username,
                password_hash=self._hash_password(password),
                role="admin"
            )
            user.id = self._repo.save(user)
            print(f"[INIT] Usuario '{username}' creado con rol admin.")

    def _hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()
