"""
models/methods.py
Representa un método cargado desde methods.json.
NO depende de la base de datos.

Campos:
  name_method  -> identificador único
  layer        -> "L3", "L4" o "L7"
  type         -> "ssh", "http" o "simulated"
  api          -> endpoint o nombre del API (URL para type=http)
  api_key      -> clave interna — nunca se muestra ni se loguea
  default_port -> puerto por defecto
  default_time -> tiempo en segundos por defecto
  enabled      -> si el método está activo
  description  -> descripción legible
"""


class Method:
    VALID_LAYERS = {"L3", "L4", "L7"}
    VALID_TYPES = {"ssh", "http", "simulated"}

    def __init__(
        self,
        name_method: str,
        layer: str,
        type: str,
        api: str,
        api_key: str,
        default_port: int,
        default_time: int,
        enabled: bool,
        description: str = ""
    ):
        self.name_method = name_method
        self.layer = layer
        self.type = type
        self.api = api
        self.api_key = api_key      # Nunca mostrar ni loguear
        self.default_port = default_port
        self.default_time = default_time
        self.enabled = enabled
        self.description = description

    def masked_api_key(self) -> str:
        return "********" if self.api_key else "N/A"

    def is_layer_valid(self) -> bool:
        return self.layer in self.VALID_LAYERS

    def is_type_valid(self) -> bool:
        return self.type in self.VALID_TYPES

    def __str__(self):
        estado = "ACTIVO" if self.enabled else "DESHABILITADO"
        return (
            f"[{self.layer}/{self.type}] {self.name_method} | "
            f"puerto={self.default_port} | tiempo={self.default_time}s | "
            f"{estado} | {self.description}"
        )

    @staticmethod
    def from_dict(data: dict) -> "Method":
        return Method(
            name_method=data["name_method"],
            layer=data["layer"],
            type=data.get("type", "simulated"),
            api=data.get("api"),        # puede ser None para simulated/ssh
            api_key=data.get("api_key"),  # puede ser None
            default_port=data.get("default_port", 80),
            default_time=data.get("default_time", 30),
            enabled=data.get("enabled", True),
            description=data.get("description", "")
        )
