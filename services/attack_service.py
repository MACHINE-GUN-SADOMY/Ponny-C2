"""
services/attack_service.py
Orquesta la creación y ejecución de un Attack autorizado.

Flujo:
  1. Validar método (existencia, enabled, layer, type)
  2. Crear objeto Attack con status="pending"
  3. Guardar en AttackRepository
  4. Ejecutar según method.type:
       "http"      -> RequestService.execute_attack()
       "ssh"       -> SSHService.execute_attack()
       "simulated" -> solo registrar
  5. Actualizar status del Attack con el resultado
  6. Registrar Ongoing con status final
  7. Guardar Log (sin api_key)

api_key se obtiene internamente desde MethodService — no se loguea ni imprime.
"""

from models.attack import Attack
from models.ongoing import Ongoing
from models.log import Log
from models.methods import Method
from services.method_service import MethodService
from services.request_service import RequestService
from services.ssh_service import SSHService
from repositories.attack_repository import AttackRepository
from repositories.ongoing_repository import OngoingRepository
from repositories.log_repository import LogRepository


class AttackService:

    def __init__(self, method_service: MethodService):
        self._methods = method_service
        self._attack_repo = AttackRepository()
        self._ongoing_repo = OngoingRepository()
        self._log_repo = LogRepository()
        self._http = RequestService()
        self._ssh = SSHService()

    def create(
        self,
        name_method: str,
        target: str,
        port: int | None,
        time: int | None,
        user_id: int | None = None,
        credentials: dict | None = None
    ) -> Attack | None:

        # 1. Validar método
        ok, error_msg = self._methods.validate(name_method)
        if not ok:
            print(f"[ATTACK ERROR] {error_msg}")
            return None

        method = self._methods.get_method(name_method)
        resolved_port = port if port is not None else method.default_port
        resolved_time = time if time is not None else method.default_time

        # 2. Crear y guardar Attack con status inicial
        attack = Attack(
            user_id=user_id,
            name_method=name_method,
            target=target,
            port=resolved_port,
            time=resolved_time,
            layer=method.layer,
            status="pending"
        )
        attack.id = self._attack_repo.save(attack)

        # 3. Ejecutar según type del método
        result = self._execute(method, attack, credentials)

        # 4. Actualizar status del Attack
        attack.status = result["status"]
        self._attack_repo.update_status(attack.id, attack.status)

        # 5. Registrar Ongoing con status final
        ongoing = Ongoing(
            user_id=user_id,
            attack_id=attack.id,
            name_method=name_method,
            target=target,
            port=resolved_port,
            time=resolved_time,
            layer=method.layer,
            status=attack.status
        )
        self._ongoing_repo.save(ongoing)

        # 6. Guardar Log (sin api_key)
        log = Log(
            user_id=user_id,
            action=f"attack:{name_method}",
            target=target,
            status=attack.status,
            message=(
                f"type={method.type} port={resolved_port} "
                f"layer={method.layer} time={resolved_time}s "
                f"result={result['message']}"
            )
        )
        self._log_repo.save(log)

        return attack

    def _execute(self, method: Method, attack: Attack, credentials=None) -> dict:
        if method.type == "http":
            return self._http.execute_attack(method, attack)
        if method.type == "ssh":
            return self._ssh.execute_attack(method, attack, credentials)
        # type == "simulated": solo registrar
        return {"status": "completed", "message": "simulated"}

    def list_attacks(self, user_id: int | None = None) -> list:
        if user_id is not None:
            return self._attack_repo.find_by_user(user_id)
        return self._attack_repo.find_all()
