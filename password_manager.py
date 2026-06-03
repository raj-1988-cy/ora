import getpass
from typing import Optional

_sudo_password: Optional[str] = None
_ssh_password:  Optional[str] = None


def collect_passwords(
    ssh_user: str,
    ssh_host: str,
    ssh_pass_from_env: Optional[str],
    ssh_key_from_env:  Optional[str],
) -> tuple[Optional[str], Optional[str]]:
    """
    Startup pe SSH aur sudo passwords collect karo.

    Returns:
        (ssh_password, sudo_password)
    """
    global _ssh_password, _sudo_password

    print()
    print("─" * 45)
    print("  Password Setup")
    print("─" * 45)

    # ── SSH password ──────────────────────────────────────────────────────
    if ssh_pass_from_env:
        _ssh_password = ssh_pass_from_env
        print("  SSH password   : loaded from .env ✓")

    elif ssh_key_from_env:
        _ssh_password = None
        print(f"  SSH auth       : key-based ({ssh_key_from_env}) ✓")

    else:
        print(f"  SSH password required for {ssh_user}@{ssh_host}")
        _ssh_password = _prompt_password("  Enter SSH password: ")

    # ── Sudo password ─────────────────────────────────────────────────────
    print()
    print("  Sudo password is used for privileged commands on the server.")
    print("  It is NEVER sent to the AI — only injected into SSH stdin.")
    print()

    choice = input("  Use same password for sudo? [yes / no / skip]: ").strip().lower()

    if choice in ("yes", "y"):
        _sudo_password = _ssh_password
        print("  Sudo password  : same as SSH ✓")

    elif choice in ("no", "n"):
        _sudo_password = _prompt_password("  Enter sudo password: ")

    else:
        _sudo_password = None
        print("  Sudo password  : not set (sudo may fail if password required)")

    print("─" * 45)
    print()
    return _ssh_password, _sudo_password


def _prompt_password(prompt_text: str) -> Optional[str]:
    """Hidden input se password lo. Blank = None."""
    try:
        pwd = getpass.getpass(prompt_text)
        return pwd if pwd.strip() else None
    except (EOFError, KeyboardInterrupt):
        print("\n[WARN] No password entered.")
        return None


def get_sudo_password() -> Optional[str]:
    """ssh_client.py call karta hai jab sudo commands run karne ho."""
    return _sudo_password


def get_ssh_password() -> Optional[str]:
    """ssh_client.py call karta hai connect time pe."""
    return _ssh_password