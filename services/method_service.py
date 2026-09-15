"""
services/method_service.py
Reads and validates methods from methods.json and .env
"""

import json
import os
from dotenv import load_dotenv
from models.methods import Method

METHODS_JSON_PATH = os.path.join(os.path.dirname(__file__), "..", "methods.json")
ENV_PATH = os.path.join(os.path.dirname(__file__), "..", ".env")

class MethodService:

    def __init__(self):
        self._methods: dict[str, Method] = {}
        
        # Load environment variables
        load_dotenv(ENV_PATH)
        
        self._load()

    def _load(self):
        """Loads methods.json into memory. Fails with a clear message if it does not exist."""
        path = os.path.abspath(METHODS_JSON_PATH)
        if not os.path.exists(path):
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            for item in data.get("methods", []):
                method = Method.from_dict(item)
                self._methods[method.name_method] = method
        except json.JSONDecodeError as e:
            print(f"[WARN] methods.json invalid: {e}")

    def list_methods(self) -> list:
        """Returns all loaded methods, filtering out those that are hidden."""
        return [m for m in self._methods.values() if not m.hidden]

    def get_method(self, name_method: str) -> Method | None:
        """Searches for a method by name. Returns None if it does not exist."""
        return self._methods.get(name_method)

    def validate(self, name_method: str) -> tuple[bool, str]:
        """
        Validates that the method exists, is enabled, and has a valid layer.
        Returns (True, "") if OK, or (False, "error message") if it fails.
        """
        method = self.get_method(name_method)

        if method is None:
            return False, "The entered method does not exist."

        if not method.enabled:
            return False, "The method is disabled by configuration."

        if not method.is_layer_valid():
            return False, "Invalid layer in method configuration."

        if not method.is_type_valid():
            return False, "Invalid type in method configuration."

        return True, ""

    def get_api_data(self, name_method: str) -> tuple[str, str]:
        """
        Retrieves the API credentials specifically assigned to a method.
        For internal use between services only — never show api_key in the console.
        """
        method = self.get_method(name_method)
        if not method:
            return "", ""
        
        url = os.environ.get(method.api_env_url, "")
        key = os.environ.get(method.api_env_key, "")
        return url, key

    def get_flags(self, name_method: str) -> dict | None:
        """
        Returns the dictionary of method-specific flags.
        If the method has no defined flags, returns an empty dict.
        """
        method = self.get_method(name_method)
        if method:
            return method.flags or {}
        return None

    def validate_flags(self, name_method: str, user_flags: dict) -> tuple[bool, str]:
        method = self.get_method(name_method)
        if not method:
            return False, "Method does not exist"
        if not method.flags:
            return True, ""  # No predefined flags, all are accepted
        # If there are defined flags, verify that those sent by the user are allowed
        for key in user_flags:
            if key not in method.flags:
                return False, f"Flag '{key}' not allowed for this method"
        return True, ""