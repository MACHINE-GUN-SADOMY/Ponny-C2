"""
services/request_service.py
Backend HTTP para métodos type="http".

Envía POST a method.api con los datos del attack.
api_key va en header Authorization si está configurada — nunca se loguea ni imprime.
"""

import requests
from models.attack import Attack
from models.methods import Method


class RequestService:

    def execute_attack(self, method: Method, attack: Attack) -> dict:
        if not method.api:
            print(f"[HTTP] No hay API configurada para el método '{method.name_method}'.")
            return {"status": "error", "message": "no_api_configured"}

        headers = {"Content-Type": "application/json"}
        if method.api_key:
            headers["Authorization"] = f"Bearer {method.api_key}"

        payload = {
            "name_method": attack.name_method,
            "target": attack.target,
            "port": attack.port,
            "time": attack.time,
            "layer": attack.layer
        }

        try:
            response = requests.post(
                method.api,
                json=payload,
                headers=headers,
                timeout=attack.time or 10
            )
            print(f"[HTTP] {method.name_method} -> {attack.target} -> {response.status_code}")
            return {"status": "completed", "message": f"http_{response.status_code}"}

        except requests.exceptions.ConnectionError:
            print(f"[HTTP] No se pudo conectar al API.")
            return {"status": "error", "message": "connection_error"}

        except requests.exceptions.Timeout:
            print(f"[HTTP] Timeout.")
            return {"status": "error", "message": "timeout"}

        except Exception as e:
            print(f"[HTTP] Error: {e}")
            return {"status": "error", "message": "error"}
