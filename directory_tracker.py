import shlex
from ssh_client import fetch_home_dir


def update_directory(cmd: str, current_dir: str) -> str:
    """
    Parse a cd command and return the new working directory path.
    Only called when the command starts with 'cd' and execution succeeded.
    """
    cmd = cmd.strip()
    if not cmd.startswith("cd"):
        return current_dir

    try:
        tokens = shlex.split(cmd)
    except ValueError:
        return current_dir

    if len(tokens) < 2:
        return current_dir

    path = tokens[1]

    if path == "-":
        return current_dir

    if path == "~" or path.startswith("~/"):
        home = fetch_home_dir()
        return home if path == "~" else home + "/" + path[2:]

    if path == "..":
        parts = current_dir.rstrip("/").split("/")
        return "/".join(parts[:-1]) or "/"

    if path.startswith("/"):
        return path

    return current_dir.rstrip("/") + "/" + path