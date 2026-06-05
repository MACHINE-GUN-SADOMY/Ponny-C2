# Ponny C2

Herramienta de consola para registrar y simular acciones de red autorizadas en entornos propios o controlados.

> Esta herramienta es exclusivamente para entornos propios, autorizados o de laboratorio.
> No implementa tráfico real, evasión ni persistencia maliciosa.
> Los attacks son acciones registradas y simuladas basadas en `methods.json`.

---

## Requisitos

- Python 3.10 o superior
- No requiere paquetes externos (usa solo la biblioteca estándar)

## Instalación

```bash
git clone https://github.com/tu-usuario/Ponny-C2.git
cd Ponny-C2
python main.py
```

Al ejecutar por primera vez se crea automáticamente la base de datos local `cnc_data.db`.

---

## Cómo ejecutar

```bash
python main.py
```

---

## Comandos disponibles

### Sin sesión activa

| Comando    | Descripción                     |
|------------|---------------------------------|
| `register` | Registrar nuevo usuario         |
| `login`    | Iniciar sesión                  |
| `help`     | Mostrar ayuda                   |
| `exit`     | Salir                           |

### Usuario (rol: `user`)

| Comando    | Descripción                              |
|------------|------------------------------------------|
| `methods`  | Listar métodos disponibles               |
| `attack`   | Crear acción de prueba autorizada        |
| `ongoing`  | Ver acciones en curso propias            |
| `logs`     | Ver historial de logs propios            |
| `logout`   | Cerrar sesión                            |
| `help`     | Mostrar ayuda                            |
| `exit`     | Salir                                    |

### Administrador (rol: `admin`)

Todo lo anterior más:

| Comando    | Descripción                              |
|------------|------------------------------------------|
| `users`    | Listar todos los usuarios registrados    |
| `ongoing`  | Ver acciones en curso de todos los usuarios |
| `logs`     | Ver logs de todos los usuarios           |

---

## Roles

- El **primer usuario registrado** obtiene rol `admin` automáticamente (bootstrap).
- Todos los usuarios siguientes obtienen rol `user`.
- Un `user` solo puede ver sus propias acciones y logs.
- Un `admin` puede ver todo.

---

## methods.json

Los métodos disponibles se definen en `methods.json`. El sistema los lee al iniciar.

Estructura de cada método:

```json
{
  "name_method": "tcp_check",
  "layer": "L4",
  "api": "tcp_check_api",
  "api_key": "...",
  "default_port": 80,
  "default_time": 30,
  "enabled": true,
  "description": "Chequeo autorizado de conectividad TCP"
}
```

| Campo          | Descripción                                              |
|----------------|----------------------------------------------------------|
| `name_method`  | Identificador único del método                           |
| `layer`        | Capa de red: `L3`, `L4` o `L7`                          |
| `api`          | Nombre del API asociado                                  |
| `api_key`      | Clave interna — nunca se muestra ni se guarda en logs    |
| `default_port` | Puerto por defecto si el usuario no ingresa uno          |
| `default_time` | Tiempo en segundos por defecto                           |
| `enabled`      | `true` para activo, `false` para deshabilitado           |
| `description`  | Descripción legible del método                           |

---

## Ejemplo de flujo de uso

```
cnc> register
  >> Username: admin
  >> Contraseña:
[OK] Primer usuario 'admin' creado. Rol asignado: admin (bootstrap).

cnc> register
  >> Username: user_normal
  >> Contraseña:
[OK] Usuario 'user_normal' creado con rol user.

cnc> login
  >> Username: user_normal
  >> Contraseña:
[OK] Sesión iniciada como 'user_normal' [user].

[user_normal]> methods
=======================================================
  MÉTODO           LAYER  PUERTO   TIEMPO   ESTADO         DESCRIPCIÓN
=======================================================
  tcp_check        L4     80       30       ACTIVO         Chequeo autorizado de conectividad TCP
  http_check       L7     443      30       ACTIVO         Chequeo autorizado de servicio HTTP/HTTPS
  ...

[user_normal]> attack
[INFO] Crear acción de prueba autorizada (attack).
  >> name_method: tcp_check
  >> target (IP, hostname o dominio): 192.168.1.10
  >> port [default: 80]:
  >> time en segundos [default: 30]:
[OK] Attack creado correctamente:
  [ATTACK id=1] method=tcp_check | target=192.168.1.10:80 | layer=L4 | time=30s | status=pending

[user_normal]> ongoing
=======================================================
  ID    MÉTODO           TARGET               PORT   TIME   LAYER  STATUS
=======================================================
  1     tcp_check        192.168.1.10         80     30     L4     pending

[user_normal]> logs
=== Historial de Logs ===
  [OK] attack:tcp_check | target=192.168.1.10 | port=80 layer=L4 time=30s status=pending | ...

[user_normal]> logout
[INFO] Sesión cerrada: user_normal

cnc> login
  >> Username: admin
  >> Contraseña:
[OK] Sesión iniciada como 'admin' [admin].

[admin]> users
=======================================================
  ID    USERNAME             ROL        CREADO
=======================================================
  1     admin                admin      ...
  2     user_normal          user       ...
```

---

## Estructura del proyecto

```
Ponny-C2/
├── main.py                    # Punto de entrada
├── methods.json               # Métodos disponibles (configurable)
├── cnc_data.db                # Base de datos SQLite (se crea al iniciar)
├── database/
│   └── database_manager.py   # Inicialización y conexión SQLite
├── models/
│   ├── user.py               # Usuario con rol admin/user
│   ├── attack.py             # Acción registrada/simulada
│   ├── ongoing.py            # Acción en curso
│   ├── log.py                # Registro de acción
│   ├── methods.py            # Método cargado desde JSON
│   └── command.py            # Comando interno de consola
├── repositories/
│   ├── user_repository.py
│   ├── attack_repository.py
│   ├── ongoing_repository.py
│   └── log_repository.py
├── services/
│   ├── user_service.py       # Registro, login, hash de contraseña
│   ├── method_service.py     # Lectura y validación de methods.json
│   ├── attack_service.py     # Flujo completo de creación de attack
│   └── log_service.py        # Consulta de logs con permisos
└── views/
    ├── console_view.py       # Funciones de entrada/salida
    └── menu_view.py          # Menú interactivo principal
```
