"""
views/menu_view.py
Menú interactivo principal.

Flujo:
  - Inicio: fase de login (solo login / help / exit)
  - Con sesión: comandos según rol
  - Dot-syntax: .método target [port] [time]
  - Después de cada comando: pausa + clear + mini-header
"""

import sys

from views.console_view import (
    print_banner, print_separator, print_separator_thin,
    print_mini_header, pause_and_clear, clear_screen,
    print_ok, print_error, print_info, ask, ask_password
)
from services.user_service import UserService
from services.log_service import LogService
from services.method_service import MethodService
from services.attack_service import AttackService
from repositories.ongoing_repository import OngoingRepository


HELP_NO_LOGIN = [
    ("login",                        "Iniciar sesión"),
    ("help",                         "Mostrar esta ayuda"),
    ("exit",                         "Salir"),
]

HELP_USER = [
    ("methods",                      "Listar métodos disponibles"),
    ("ongoing",                      "Ver acciones en curso propias"),
    ("logs",                         "Ver historial de logs propios"),
    (".método target [port] [time]", "Ejecutar método  ej: .tcp 10.0.0.1 80 30"),
    ("clear / cls",                  "Limpiar pantalla"),
    ("logout",                       "Cerrar sesión"),
    ("help",                         "Mostrar esta ayuda"),
    ("exit",                         "Salir"),
]

HELP_ADMIN = [
    ("register",                     "Registrar nuevo usuario"),
    ("users",                        "Listar usuarios registrados"),
    ("methods",                      "Listar métodos disponibles"),
    ("ongoing",                      "Ver todas las acciones en curso"),
    ("logs",                         "Ver todos los logs"),
    (".método target [port] [time]", "Ejecutar método  ej: .tcp 10.0.0.1 80 30"),
    ("clear / cls",                  "Limpiar pantalla"),
    ("logout",                       "Cerrar sesión"),
    ("help",                         "Mostrar esta ayuda"),
    ("exit",                         "Salir"),
]


class MenuView:
    def __init__(self):
        self._users = UserService()
        self._logs = LogService()
        self._method_service = MethodService()
        self._attack_service = AttackService(self._method_service)
        self._ongoing_repo = OngoingRepository()
        self._current_user = None

    def set_current_user(self, user):
        """Pre-setea usuario para autologin (modo SSH / ForceCommand)."""
        self._current_user = user

    def run(self):
        clear_screen()
        print_banner()
        while True:
            self._login_phase()
            if self._current_user:
                clear_screen()
                print_banner()
                self._menu_phase()
            # Después de logout regresa a login_phase

    # ------------------------------------------------------------------ #
    #  Fases
    # ------------------------------------------------------------------ #

    def _login_phase(self):
        """Acepta solo login / help / exit hasta que el usuario inicie sesión."""
        print_info("Inicia sesión para acceder al CNC.")
        while not self._current_user:
            try:
                cmd = input("\n  cnc> ").strip().lower()
                if cmd == "":
                    continue
                elif cmd == "exit":
                    print_info("Cerrando herramienta...")
                    sys.exit(0)
                elif cmd == "login":
                    self._login()
                elif cmd == "help":
                    self._show_help()
                else:
                    print_error("Debes iniciar sesión primero. Usa 'login'.")
            except KeyboardInterrupt:
                print()
                print_info("Interrupción detectada. Escribe 'exit' para salir.")

    def _menu_phase(self):
        """Bucle principal con sesión activa."""
        while self._current_user:
            try:
                raw = input(f"\n  [{self._current_user.username}]> ").strip()
                cmd = raw.lower()

                if cmd == "":
                    continue

                do_pause = True

                if cmd == "help":
                    self._show_help()
                elif cmd == "exit":
                    print_info("Cerrando herramienta...")
                    sys.exit(0)
                elif cmd == "logout":
                    self._logout()
                    do_pause = False
                elif cmd in ("clear", "cls"):
                    clear_screen()
                    print_mini_header()
                    do_pause = False  # clear no necesita pausa adicional
                elif cmd == "methods":
                    self._list_methods()
                elif cmd == "ongoing":
                    self._show_ongoing()
                elif cmd == "logs":
                    self._show_logs()
                elif cmd == "users":
                    self._require_admin(self._users_list)
                elif cmd == "register":
                    self._require_admin(self._register)
                elif cmd.startswith("."):
                    self._run_method_command(raw)
                else:
                    print_error(f"Comando desconocido: '{cmd}'. Escribe 'help'.")

                if do_pause:
                    pause_and_clear()

            except KeyboardInterrupt:
                print()
                print_info("Interrupción detectada. Escribe 'exit' para salir.")

    # ------------------------------------------------------------------ #
    #  Control de acceso
    # ------------------------------------------------------------------ #

    def _require_admin(self, handler):
        if not self._current_user.is_admin():
            print_error("No tienes permisos para usar este comando.")
            return
        handler()

    # ------------------------------------------------------------------ #
    #  Auth
    # ------------------------------------------------------------------ #

    def _login(self):
        username = ask("Username")
        password = ask_password("Contraseña")
        user = self._users.login(username, password)
        if not user:
            print_error("Credenciales incorrectas.")
            return
        self._current_user = user
        print_ok(f"Sesión iniciada como '{user.username}' [{user.role}].")

    def _logout(self):
        print_info(f"Sesión cerrada: {self._current_user.username}")
        self._current_user = None

    def _register(self):
        """Registro de nuevo usuario — solo admin."""
        print_separator()
        print("  REGISTRAR NUEVO USUARIO")
        print_separator_thin()
        username = ask("Username")
        if not username:
            print_error("El username no puede estar vacío.")
            return
        password = ask_password("Contraseña")
        if not password:
            print_error("La contraseña no puede estar vacía.")
            return
        try:
            user = self._users.register(username, password)
            print_ok(f"Usuario '{user.username}' creado con rol '{user.role}'.")
        except ValueError as e:
            print_error(str(e))

    # ------------------------------------------------------------------ #
    #  Handlers de display
    # ------------------------------------------------------------------ #

    def _show_help(self):
        if not self._current_user:
            entries = HELP_NO_LOGIN
        elif self._current_user.is_admin():
            entries = HELP_ADMIN
        else:
            entries = HELP_USER

        print_separator()
        print("  AYUDA — Ponny C2")
        print_separator_thin()
        print(f"  {'COMANDO':<35} DESCRIPCIÓN")
        print_separator_thin()
        for name, desc in entries:
            print(f"  {name:<35} {desc}")
        print_separator()

    def _list_methods(self):
        methods = self._method_service.list_methods()
        print_separator()
        print("  MÉTODOS DISPONIBLES")
        print_separator_thin()
        if not methods:
            print_info("No hay métodos cargados en methods.json.")
            print_separator()
            return
        print(f"  {'MÉTODO':<8} {'LAYER':<6} {'TIPO':<12} {'PUERTO':<8} {'ESTADO':<14} DESCRIPCIÓN")
        print_separator_thin()
        for m in methods:
            estado = "ACTIVO" if m.enabled else "DESHABILITADO"
            print(
                f"  {m.name_method:<8} {m.layer:<6} {m.type:<12} "
                f"{m.default_port:<8} {estado:<14} {m.description}"
            )
        print_separator()

    def _run_method_command(self, raw: str):
        """Parsea y ejecuta: .método target [port] [time]"""
        parts = raw[1:].split()

        if not parts:
            print_error("Sintaxis: .método target [port] [time]")
            return

        name_method = parts[0].lower()

        if len(parts) < 2:
            print_error(f"Falta el target. Ejemplo: .{name_method} 192.168.1.10")
            return

        target   = parts[1]
        port     = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else None
        time_val = int(parts[3]) if len(parts) > 3 and parts[3].isdigit() else None

        method = self._method_service.get_method(name_method)
        if not method:
            print_error("El método ingresado no existe.")
            return

        credentials = None
        if method.type == "ssh":
            print_separator_thin()
            print_info("Credenciales del CNC para autorizar el probe SSH:")
            ssh_user = ask("Username")
            ssh_pass = ask_password("Contraseña")
            authorized = self._users.login(ssh_user, ssh_pass)
            if not authorized:
                print_error("Usuario SSH no autorizado en la DB.")
                return
            credentials = {"username": ssh_user, "password": ssh_pass}

        attack = self._attack_service.create(
            name_method=name_method,
            target=target,
            port=port,
            time=time_val,
            user_id=self._current_user.id,
            credentials=credentials
        )

        if attack:
            print_separator()
            print_ok("Acción registrada:")
            print(f"  {attack}")
            print_separator()

    def _show_ongoing(self):
        ongoings = self._ongoing_repo.find_visible_for_user(self._current_user)
        print_separator()
        print("  ACCIONES EN CURSO")
        print_separator_thin()
        if not ongoings:
            print_info("Sin acciones en curso registradas.")
            print_separator()
            return
        print(f"  {'ID':<5} {'MÉTODO':<8} {'TARGET':<22} {'PORT':<6} {'TIME':<6} {'LAYER':<6} STATUS")
        print_separator_thin()
        for o in ongoings:
            print(
                f"  {o.id:<5} {o.name_method:<8} {o.target:<22} "
                f"{o.port:<6} {o.time:<6} {o.layer:<6} {o.status}"
            )
        print_separator()

    def _show_logs(self):
        logs = self._logs.get_logs(self._current_user)
        print_separator()
        print("  HISTORIAL DE LOGS")
        print_separator_thin()
        if not logs:
            print_info("Sin registros.")
            print_separator()
            return
        print(f"  {'STATUS':<12} {'ACCIÓN':<18} {'TARGET':<20} MENSAJE")
        print_separator_thin()
        for log in logs:
            print(
                f"  [{log.status.upper():<10}] {log.action:<18} "
                f"{log.target:<20} {log.message[:38]}"
            )
        print_separator()

    def _users_list(self):
        users = self._users.list_users()
        print_separator()
        print("  USUARIOS REGISTRADOS")
        print_separator_thin()
        if not users:
            print_info("Sin usuarios registrados.")
            print_separator()
            return
        print(f"  {'ID':<5} {'USERNAME':<20} {'ROL':<10} CREADO")
        print_separator_thin()
        for u in users:
            print(f"  {u.id:<5} {u.username:<20} {u.role:<10} {u.created_at or ''}")
        print_separator()
