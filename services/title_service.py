"""
services/title_service.py
Service to generate terminal window titles for SSH clients.
"""

from repositories.ongoing_repository import OngoingRepository
from models.user import User

class TitleService:
    def __init__(self):
        self.ongoing_repo = OngoingRepository()

    def parse_client_name(self, remote_version: str) -> str:
        """Parses the SSH client's remote version string to get a human-readable name."""
        if not remote_version:
            return "Unknown"
        
        rv_lower = remote_version.lower()
        if "kitty" in rv_lower:
            return "KiTTY"
        elif "putty" in rv_lower:
            return "PuTTY"
        elif "termius" in rv_lower:
            return "Termius"
        elif "openssh" in rv_lower:
            return "Linux (OpenSSH)"
        elif "moba" in rv_lower:
            return "MobaXterm"
        elif "securecrt" in rv_lower:
            return "SecureCRT"
        
        # Default to showing the raw version or a generic name
        return "Unknown SSH Client"

    def generate_title_sequence(self, user: User, remote_version: str) -> str:
        client_name = self.parse_client_name(remote_version)
        ongoing_count = self.ongoing_repo.count_by_user(user.id)
        
        username = user.username.upper() if user.username else "UNKNOWN"
        role = user.role.upper() if user.role else "USER"
        
        title = f"Ponny Network | Name: {username} | Role: {role} | Ongoing: {ongoing_count} | Client: {client_name}"
        
        # ANSI sequence for changing the window title
        return f"\033]0;{title}\007"
