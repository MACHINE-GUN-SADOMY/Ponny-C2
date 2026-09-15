"""
models/methods.py
Represents a method loaded from methods.json.
NOT dependent on the database.

Fields:
  name_method  -> unique identifier
  layer        -> "L3", "L4" or "L7"
  type         -> "ssh", "http", "simulated", "ddos" or "mix"
  api          -> endpoint or API name (URL for type=http)
  api_env_url  -> environment variable name for the API URL
  api_env_key  -> environment variable name for the API KEY
  api_format   -> "json_post" (default) or "get_path"
  param_map    -> optional dict remapping internal keys to URL placeholder names
                  e.g. {"ip": "target", "time_duration": "time"}
  default_port -> default port
  default_time -> default time in seconds
  enabled      -> whether the method is active
  description  -> human-readable description
  flags        -> specific attack flags (dict)
  sub_methods  -> list of sub-method names (for type="mix")
"""


class Method:
    VALID_LAYERS = {"L3", "L4", "L7"}
    VALID_TYPES = {"ssh", "http", "simulated", "ddos", "mix"}

    def __init__(
        self,
        name_method: str,
        layer: str,
        type: str,
        default_port: int,
        default_time: int,
        enabled: bool,
        description: str = "",
        api_name: str = None,
        api_env_url: str = "API1_URL",
        api_env_key: str = "API1_KEY",
        api_format: str = "json_post",
        param_map: dict = None,
        flags: dict = None,
        sub_methods: list = None,
        hidden: bool = False,
    ):
        self.name_method = name_method
        self.layer = layer
        self.type = type
        self.api_name = api_name if api_name else name_method
        self.api_env_url = api_env_url
        self.api_env_key = api_env_key
        self.api_format = api_format
        # param_map remaps internal field names to the URL placeholder names this API expects
        self.param_map: dict = param_map if isinstance(param_map, dict) else {}
        self.default_port = default_port
        self.default_time = default_time
        self.enabled = enabled
        self.description = description
        self.hidden = hidden
        # Ensure flags is always a dict (never None or tuple)
        self.flags = flags if isinstance(flags, dict) else {}
        self.sub_methods = sub_methods if sub_methods is not None else []

    def is_layer_valid(self) -> bool:
        return self.layer in self.VALID_LAYERS

    def is_type_valid(self) -> bool:
        return self.type in self.VALID_TYPES

    def __str__(self):
        estado = "ACTIVE" if self.enabled else "DISABLED"
        visibilidad = "HIDDEN" if self.hidden else "VISIBLE"
        return (
            f"[{self.layer}/{self.type}] {self.name_method} (api: {self.api_name}) | "
            f"port={self.default_port} | time={self.default_time}s | "
            f"{estado} | {visibilidad} | {self.description}"
        )

    @classmethod
    def from_dict(cls, data: dict) -> "Method":
        return cls(
            name_method=data["name_method"],
            layer=data["layer"],
            type=data.get("type", "simulated"),
            api_name=data.get("api_name"),
            default_port=data.get("default_port", 80),
            default_time=data.get("default_time", 30),
            enabled=data.get("enabled", True),
            hidden=data.get("hidden", False),
            description=data.get("description", ""),
            api_env_url=data.get("api_env_url", "API1_URL"),
            api_env_key=data.get("api_env_key", "API1_KEY"),
            api_format=data.get("api_format", "json_post"),
            param_map=data.get("param_map", {}),
            flags=data.get("flags", {}),
            sub_methods=data.get("sub_methods", [])
        )