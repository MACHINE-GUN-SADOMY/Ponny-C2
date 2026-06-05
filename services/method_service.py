"""
services/method_service.py
Lee y valida métodos desde methods.json.
NO usa la base de datos. Los métodos viven en el archivo de configuración.

Responsabilidades:
  - Cargar methods.json al inicio
  - Listar métodos disponibles
  - Validar existencia, enabled y layer
  - Entregar api y api_key al AttackService (nunca al usuario en consola)
"""

import json
import os
from models.methods import Method

METHODS_JSON_PATH = os.path.join(os.path.dirname(__file__), "..", "methods.json")


class MethodService:

    def __init__(self):
        self._methods: dict[str, Method] = {}
        self._load()

    def _load(self):
        """Carga methods.json en memoria. Falla con mensaje claro si no existe."""
        path = os.path.abspath(METHODS_JSON_PATH)
        if not os.path.exists(path):
            print(f"[METHOD ERROR] No se encontró el archivo: {path}")
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            for item in data.get("methods", []):
                method = Method.from_dict(item)
                self._methods[method.name_method] = method
            print(f"[METHOD] {len(self._methods)} método(s) cargado(s) desde methods.json")
        except json.JSONDecodeError as e:
            print(f"[METHOD ERROR] JSON inválido en methods.json: {e}")

    def list_methods(self) -> list:
        """Retorna todos los métodos cargados."""
        return list(self._methods.values())

    def get_method(self, name_method: str) -> Method | None:
        """Busca un método por nombre. Retorna None si no existe."""
        return self._methods.get(name_method)

    def validate(self, name_method: str) -> tuple[bool, str]:
        """
        Valida que el método exista, esté habilitado y tenga layer válido.
        Retorna (True, "") si todo OK, o (False, "mensaje de error") si falla.
        """
        method = self.get_method(name_method)

        if method is None:
            return False, "El método ingresado no existe."

        if not method.enabled:
            return False, "El método está deshabilitado."

        if not method.is_layer_valid():
            return False, "Layer inválido en configuración del método."

        if not method.is_type_valid():
            return False, "Tipo inválido en configuración del método."

        return True, ""

    def get_api_data(self, name_method: str) -> tuple[str, str] | None:
        """
        Retorna (api, api_key) del método.
        Solo para uso interno entre services — nunca mostrar api_key en consola.
        """
        method = self.get_method(name_method)
        if method:
            return method.api, method.api_key
        return None
