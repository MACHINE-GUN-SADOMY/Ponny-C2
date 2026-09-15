import os
import sys
import getpass

# Force UTF-8 on Windows to support UI Unicode characters
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

SEPARATOR      = "═" * 57
SEPARATOR_THIN = "─" * 57

PONNY_BANNER = r"""
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣔⣠⣆⣰⣄⡀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢐⣒⣶⢟⣭⢾⣷⣿⣤⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢤⣿⣿⣵⣿⢿⡿⢿⣷⣷⣂
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢰⣿⢟⣽⣯⡺⣿⠁⠀⠈⠱⠿
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣩⣷⣿⣷⣭⢷⠽⣆⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⢀⢤⣤⣲⣻⣿⣿⣿⣯⣯⣿⣯⡿⣵⣴⢶⡄
⠀⢠⣄⣀⣀⣴⡶⣶⣯⡥⣽⣿⢿⣿⣿⣹⣷⡿⠟⠛⠛⢹⡄⢸⠇
⢀⣨⣿⣿⣿⣻⣾⣿⡾⣿⣿⣿⣿⡿⠿⠟⠋⠀⠀⠀⢸⡽⣵⡿⠁
⠹⠸⠋⠉⢁⣾⣿⠷⣻⣿⣿⡟⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⣼⠟⠉⣱⣾⠿⠛⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⣜⠃⠀⢀⡟⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⢀⣼⠏⢀⣤⡿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠈⠉⠀⠈⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
"""


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_banner():
    print(SEPARATOR)
    print(PONNY_BANNER)
    print("                    P O N N Y   C 2")
    print("         Created by M A C H I N E - G U N - S A D O M Y")
    print(SEPARATOR)


def print_mini_header():
    """Compact header — displayed after clear_screen."""
    print(SEPARATOR_THIN)
    print("  Ponny C2  ─  type 'help' to see commands")
    print(SEPARATOR_THIN)


def pause_and_clear():
    """Waits for user confirmation, then clears screen."""
    input("\n  Press Enter to continue...")
    clear_screen()
    print_mini_header()


def print_separator():
    print(SEPARATOR)


def print_separator_thin():
    print(SEPARATOR_THIN)


def print_ok(msg: str):
    print(f"  [OK]    {msg}")


def print_error(msg: str):
    print(f"  [ERROR] {msg}")


def print_info(msg: str):
    print(f"  [INFO]  {msg}")


def ask(prompt: str) -> str:
    return input(f"  >> {prompt}: ").strip()


def ask_int(prompt: str, default: int = 22) -> int:
    val = ask(f"{prompt} [{default}]")
    if val == "":
        return default
    try:
        return int(val)
    except ValueError:
        print_error("Invalid value, using default.")
        return default


def ask_password(prompt: str = "Password") -> str:
    return getpass.getpass(f"  >> {prompt}: ")
