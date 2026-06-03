import os
import shlex

# ─── Primary binary block list ────────────────────────────────────────────────
BLOCKED_BINARIES = {
    "rm", "shutdown", "reboot", "mkfs", "dd",
    "chmod", "chown", "kill", "pkill", "fdisk",
    "parted", "format", "wipefs", "shred",
}

# ─── Command injection patterns ───────────────────────────────────────────────
# NOTE: | (pipe) is intentionally ALLOWED for normal Linux monitoring commands
#       e.g.  ps aux | head -20   /   journalctl -n 50 | grep ERROR
#
# BLOCKED: ; (command chaining)   & (background/AND)
#          `cmd` (backtick sub)   $( ) (dollar-paren sub)

BLOCKED_PATTERNS = [
    (";",   "semicolon command chaining"),
    ("&",   "& operator (chaining / background)"),
    ("`",   "backtick command substitution"),
    ("$(",  "command substitution $()"),
]


def is_safe(cmd: str) -> tuple[bool, str]:
    """
    Returns (safe: bool, reason: str).

    Allows:
      | (pipe)   >  >> (redirect)   $VAR (variable reference)

    Blocks:
      ; & ` $()  (injection / chaining vectors)
      Blocked primary binaries (rm, shutdown, etc.)
    """
    for pattern, description in BLOCKED_PATTERNS:
        if pattern in cmd:
            return False, f"Blocked pattern detected: {description}"

    # Parse the first segment (before any pipe) to check the primary binary
    first_segment = cmd.split("|")[0].strip()
    try:
        tokens = shlex.split(first_segment)
    except ValueError as e:
        return False, f"Command parse error: {e}"

    if not tokens:
        return False, "Empty command"

    binary = os.path.basename(tokens[0])
    if binary in BLOCKED_BINARIES:
        return False, f"Blocked binary: '{binary}'"

    return True, "ok"