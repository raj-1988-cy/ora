import shlex
from pathlib import Path
import paramiko

_connections: dict[str, paramiko.SSHClient] = {}


def _make_client(server: dict) -> paramiko.SSHClient:

    ssh = paramiko.SSHClient()

    known_hosts = Path.home() / ".ssh" / "known_hosts"

    if known_hosts.exists():
        ssh.load_host_keys(str(known_hosts))

    ssh.set_missing_host_key_policy(
        paramiko.AutoAddPolicy()
    )

    kwargs = {
        "hostname": server["host"],
        "username": server["user"],
        "timeout": 15,
    }

    if server.get("key"):

        kwargs["key_filename"] = server["key"]

        auth_method = f"SSH key: {server['key']}"

    elif server.get("password"):

        kwargs["password"] = server["password"]

        auth_method = "password authentication"

    else:
        raise ValueError(
            "No SSH key or password configured."
        )

    print(
        f"[SSH] Connecting to "
        f"{server['name']} "
        f"using {auth_method}"
    )

    ssh.connect(**kwargs)

    print(
        f"[SUCCESS] Connected to "
        f"{server['host']}"
    )

    return ssh


def get_ssh(server: dict) -> paramiko.SSHClient:

    name = server["name"]

    try:

        conn = _connections.get(name)

        if (
            conn
            and conn.get_transport()
            and conn.get_transport().is_active()
        ):
            return conn

    except Exception:
        pass

    _connections[name] = _make_client(server)

    return _connections[name]


def run_ssh(cmd: str, server: dict) -> tuple[str, bool]:

    try:

        ssh = get_ssh(server)

        print(f"\n[COMMAND]\n{cmd}\n")

        _, stdout, stderr = ssh.exec_command(
            cmd,
            timeout=60
        )

        out = stdout.read().decode(
            errors="replace"
        ).strip()

        err = stderr.read().decode(
            errors="replace"
        ).strip()

        code = stdout.channel.recv_exit_status()

        if code == 0:

            return (
                out or "(command completed successfully)",
                True
            )

        return (
            err or out or f"Exited with code {code}",
            False
        )

    except Exception as e:

        _connections.pop(server["name"], None)

        return (f"SSH error: {e}", False)


def fetch_home_dir(server: dict) -> str:

    output, ok = run_ssh("echo $HOME", server)

    if ok and output.startswith("/"):
        return output.strip()

    return f"/home/{server['user']}"


def run_in_dir(
    cmd: str,
    current_dir: str,
    server: dict
) -> tuple[str, bool]:

    full = (
        f"cd {shlex.quote(current_dir)} "
        f"&& {cmd}"
    )

    return run_ssh(full, server)


def close_all():

    for name, conn in _connections.items():

        try:

            conn.close()

            print(
                f"[SSH] Closed connection to {name}"
            )

        except Exception:
            pass

    _connections.clear()
