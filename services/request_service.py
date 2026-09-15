"""
services/request_service.py
HTTP backend for methods type="http".

Sends POST to method.api with the attack data.
api_key goes in the Authorization header if configured — never logged or printed.
"""

import requests
from models.attack import Attack
from models.methods import Method


class RequestService:

    def execute_attack(self, method: Method, attack: Attack, api_base_url: str, api_key: str) -> dict:
        if not api_base_url:
            return {"status": "error", "message": "no_api_configured"}

        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"

        payload = {
            "name_method": method.api_name,  # Send the real API method name
            "target": attack.target,
            "port": attack.port,
            "time": attack.time,
            "layer": attack.layer
        }

        try:
            response = requests.post(
                api_base_url,
                json=payload,
                headers=headers,
                timeout=attack.time or 10
            )
            return {"status": "completed", "message": f"http_{response.status_code}"}

        except requests.exceptions.ConnectionError:
            return {"status": "error", "message": "connection_error"}

        except requests.exceptions.Timeout:
            return {"status": "error", "message": "timeout"}

        except Exception:
            return {"status": "error", "message": "error"}
