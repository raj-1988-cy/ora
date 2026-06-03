from tasks import detect_task
from ai_engine import get_ai_command, add_oracle_context, reset_oracle_history, get_oracle_session_active
from ssh_client import get_ssh, run_in_dir, fetch_home_dir, close_all
from directory_tracker import update_directory
from config import SERVERS


def print_banner() -> None:
    print("=" * 50)
    print("   AI DevOps Agent — RHEL SSH Terminal")
    print("=" * 50)
    print("Commands:")
    print("  exit / quit         → close agent")
    print("  exit oracle         → end oracle session")
    print("  Type naturally      → agent converts to command")
    print("=" * 50)


def run_linux() -> None:
    print_banner()

    server = SERVERS[0]
    print(f"\n[Connecting] {server['user']}@{server['host']} ...")

    try:
        get_ssh(server)
        print("[Connected] SSH connection established.\n")
    except Exception as e:
        print(f"[FATAL] SSH connection failed: {e}")
        print("Check your .env file: SSH_HOST_1, SSH_USER_1, SSH_PASS_1")
        return

    current_dir = fetch_home_dir(server)
    print(f"Working directory: {current_dir}\n")

    while True:
        # ── Show oracle mode indicator ─────────────────────────────────────
        if get_oracle_session_active():
            prompt = "[ORACLE MODE] You: "
        else:
            prompt = "You: "

        try:
            user_input = input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            print("\n[Goodbye]")
            break

        if not user_input:
            continue

        # ── Global exit ────────────────────────────────────────────────────
        if user_input.lower() in ("exit", "quit"):
            print("[Goodbye]")
            break

        # ── Oracle session exit — FIX: handle BEFORE get_ai_command ───────
        if user_input.lower().strip() in ("exit oracle", "quit oracle"):
            reset_oracle_history()
            print("[INFO] Oracle session ended. Back to normal mode.\n")
            continue

        # ── Task detection (hardcoded fast path) ──────────────────────────
        cmd = detect_task(user_input)
        source = "TASK"

        # ── AI fallback ────────────────────────────────────────────────────
        if not cmd:
            if not get_oracle_session_active():
                print("(asking AI...)")
            cmd, oracle_mode = get_ai_command(user_input)
            source = "AI"
        else:
            oracle_mode = False

        # ── ORACLE MODE: run commands automatically ────────────────────────
        if oracle_mode:
            if cmd:
                output, success = run_in_dir(cmd, current_dir, server)
                status = "Output" if success else "Error"
                print(f"\n{status}:\n{output}\n")
                # Feed result back to oracle conversation history
                add_oracle_context("user", f"Command output:\n{output}")
            continue

        # ── NORMAL MODE ────────────────────────────────────────────────────
        if not cmd:
            print("[INFO] Could not generate a command for that request.\n")
            continue

        print(f"\nSource  : {source}")
        print(f"Command : {cmd}")

        # Confirm before running
        try:
            action = input("\nRun this? [yes / no / edit: <cmd>] : ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\n[Goodbye]")
            break

        if action in ("no", "n"):
            print("Cancelled.\n")
            continue

        if action.startswith("edit:"):
            edited = action[5:].strip()
            if edited:
                cmd = edited
            else:
                print("[WARN] Empty edit ignored.\n")
                continue

        if action not in ("yes", "y") and not action.startswith("edit:"):
            print("Cancelled.\n")
            continue

        # Execute
        print(f"\nDirectory : {current_dir}")
        output, success = run_in_dir(cmd, current_dir, server)

        if success and cmd.strip().startswith("cd"):
            current_dir = update_directory(cmd, current_dir)

        print(f"\n{'Output' if success else 'Error'}:\n{output}\n")

    close_all()


if __name__ == "__main__":
    run_linux()