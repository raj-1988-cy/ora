# from langchain_openai import ChatOpenAI
# from openai import OpenAI
# import os
# from dotenv import load_dotenv
# import paramiko

# load_dotenv()

# # ---------------- AI CONFIG ----------------
# client = OpenAI(
#     api_key=os.getenv("GITHUB_TOKEN"),
#     base_url="https://models.inference.ai.azure.com"
# )

# # ---------------- SSH CONFIG ----------------
# HOST = os.getenv("SSH_HOST")
# USER = os.getenv("SSH_USER")
# PASSWORD = os.getenv("SSH_PASS")
# KEY_PATH = os.getenv("SSH_KEY")

# # ---------------- STATE ----------------
# current_dir = "/home/surya"

# # ---------------- TASK DEFINITIONS ----------------
# TASKS = {
#     "create_10_digit_file": {
#         "keywords": ["10 digit", "file sp", "random number", "create sp"],
#         "command": "shuf -i 1000000000-9999999999 -n 1 > sp"
#     },
#     "show_file": {
#         "keywords": ["show sp", "cat sp", "display sp"],
#         "command": "cat sp"
#     },
#     "list_files": {
#         "keywords": ["list files", "show files", "ls"],
#         "command": "ls"
#     }
# }

# # ---------------- AI PROMPT ----------------
# SYSTEM_PROMPT = """
# You are a DevOps assistant.

# Convert user input into safe Linux commands.

# Rules:
# - Only safe commands
# - Do NOT hallucinate file names
# - Fix user intent
# - Return ONLY command

# Example:
# "check disk" → df -h
# """

# # ---------------- SAFETY ----------------
# BLOCKED = ["rm", "shutdown", "reboot", "mkfs", "dd", "chmod", "chown"]

# def is_safe(cmd):
#     return not any(b in cmd for b in BLOCKED)

# # ---------------- TASK DETECTION ----------------
# def detect_task(user_input):
#     user_input = user_input.lower()

#     for task in TASKS.values():
#         for keyword in task["keywords"]:
#             if keyword in user_input:
#                 return task["command"]

#     return None

# # ---------------- AI COMMAND ----------------
# def get_ai_command(user_input):
#     response = client.chat.completions.create(
#         model="gpt-4o-mini",
#         messages=[
#             {"role": "system", "content": SYSTEM_PROMPT},
#             {"role": "user", "content": user_input}
#         ]
#     )

#     cmd = response.choices[0].message.content.strip()
#     return cmd.replace("```bash", "").replace("```", "").strip()

# # ---------------- SSH EXEC ----------------
# def run_ssh(cmd):
#     try:
#         ssh = paramiko.SSHClient()
#         ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

#         if KEY_PATH:
#             ssh.connect(HOST, username=USER, key_filename=KEY_PATH)
#         else:
#             ssh.connect(HOST, username=USER, password=PASSWORD)

#         stdin, stdout, stderr = ssh.exec_command(cmd)

#         output = stdout.read().decode()
#         error = stderr.read().decode()

#         ssh.close()

#         return output if output else error

#     except Exception as e:
#         return f"❌ SSH Error: {e}"

# # ---------------- DIRECTORY TRACK ----------------
# def update_directory(cmd, current_dir):
#     if not cmd.startswith("cd "):
#         return current_dir

#     path = cmd.replace("cd ", "").strip()

#     if "&&" in path:
#         path = path.split("&&")[0].strip()

#     if path == "~":
#         return "/home/surya"

#     elif path == "..":
#         return "/".join(current_dir.rstrip("/").split("/")[:-1]) or "/"

#     elif path.startswith("/"):
#         return path

#     else:
#         return current_dir.rstrip("/") + "/" + path

# # ---------------- MAIN LOOP ----------------
# print("💬 Task-Based AI Agent (Stable)\n")

# while True:
#     user_input = input("You: ")

#     if user_input.lower() in ["exit", "quit"]:
#         print("👋 Goodbye!")
#         break

#     # STEP 1: Try task detection
#     cmd = detect_task(user_input)

#     source = "TASK"

#     # STEP 2: Fallback to AI
#     if not cmd:
#         cmd = get_ai_command(user_input)
#         source = "AI"

#     print(f"\n🤖 Source: {source}")
#     print("\n💻 Suggested Command:")
#     print(cmd)

#     # STEP 3: Safety check
#     if not is_safe(cmd):
#         print("❌ Unsafe command blocked\n")
#         continue

#     # STEP 4: Approval
#     while True:
#         action = input("\n👉 yes / no / edit: ").strip()

#         if action.lower() in ["yes", "y"]:
#             final_cmd = cmd
#             break

#         elif action.lower().startswith("edit:"):
#             final_cmd = action.replace("edit:", "").strip()
#             break

#         elif action.lower() in ["no", "n"]:
#             print("❌ Cancelled\n")
#             final_cmd = None
#             break

#         else:
#             print("⚠️ Invalid input")

#     if not final_cmd:
#         continue

#     # STEP 5: Execute
#     full_cmd = f"cd {current_dir} && {final_cmd}"

#     print(f"\n📁 Current Dir: {current_dir}")
#     print(f"⚙️ Executing: {full_cmd}\n")

#     result = run_ssh(full_cmd)

#     # STEP 6: Update directory
#     current_dir = update_directory(final_cmd, current_dir)

#     # STEP 7: Handle empty output
#     if not result.strip():
#         result = "✅ Command executed (no output)"

#     print("📤 Output:\n", result, "\n")





import os
import shlex
import paramiko
from openai import OpenAI
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ---------------- PROMPT LOADING ----------------
def load_system_prompt(path: str = "prompt.md") -> str:
    """Load system prompt from a markdown file. Falls back to a safe default."""
    prompt_path = Path(path)
    if prompt_path.exists():
        content = prompt_path.read_text(encoding="utf-8").strip()
        if content:
            print(f"[INFO] Loaded system prompt from '{path}' ({len(content)} chars)")
            return content
    print(f"[WARN] '{path}' not found or empty — using built-in default prompt.")
    return """
You are a DevOps assistant.

Convert user input into safe Linux commands.

Rules:
- Only safe, non-destructive commands
- Do NOT hallucinate file names
- Fix user intent
- Return ONLY the raw command — no markdown, no backticks, no explanation

Example:
"check disk" → df -h
""".strip()

# ---------------- AI CONFIG ----------------
client = OpenAI(
    api_key=os.getenv("GITHUB_TOKEN"),
    base_url="https://models.inference.ai.azure.com"
)

SYSTEM_PROMPT = load_system_prompt("prompt.md")

# ---------------- SSH CONFIG ----------------
HOST     = os.getenv("SSH_HOST")
USER     = os.getenv("SSH_USER")
PASSWORD = os.getenv("SSH_PASS")
KEY_PATH = os.getenv("SSH_KEY")

# ---------------- SAFETY ----------------
# Commands that must never be the primary binary
BLOCKED_BINARIES = {
    "rm", "shutdown", "reboot", "mkfs", "dd",
    "chmod", "chown", "kill", "pkill", "fdisk",
    "parted", "format", "wipefs", "shred",
}

# Shell metacharacters that could chain or inject commands
SHELL_METACHARACTERS = set(";&|`$()")

def is_safe(cmd: str) -> tuple[bool, str]:
    """
    Returns (safe: bool, reason: str).
    Checks:
      1. No shell metacharacters (prevents injection / chaining)
      2. First token is not a blocked binary
    """
    # 1. Reject shell metacharacters
    for ch in SHELL_METACHARACTERS:
        if ch in cmd:
            return False, f"Shell metacharacter '{ch}' detected — possible injection"

    # 2. Parse and check first token
    try:
        tokens = shlex.split(cmd)
    except ValueError as e:
        return False, f"Command parse error: {e}"

    if not tokens:
        return False, "Empty command"

    binary = os.path.basename(tokens[0])  # handles /bin/rm → rm
    if binary in BLOCKED_BINARIES:
        return False, f"Blocked binary: '{binary}'"

    return True, "ok"

# ---------------- TASK DEFINITIONS ----------------
TASKS: dict[str, dict] = {
    "create_10_digit_file": {
        "keywords": ["10 digit", "file sp", "random number", "create sp"],
        "command": "shuf -i 1000000000-9999999999 -n 1 > sp",
    },
    "show_file": {
        "keywords": ["show sp", "cat sp", "display sp"],
        "command": "cat sp",
    },
    "list_files": {
        "keywords": ["list files", "show files", "ls"],
        "command": "ls",
    },
}

# ---------------- TASK DETECTION ----------------
def detect_task(user_input: str) -> str | None:
    lower = user_input.lower()
    for task in TASKS.values():
        for keyword in task["keywords"]:
            if keyword in lower:
                return task["command"]
    return None

# ---------------- AI COMMAND ----------------
def get_ai_command(user_input: str) -> str | None:
    """Call the AI to generate a command. Returns None on any failure."""
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            max_tokens=256,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": user_input},
            ],
        )
        raw = response.choices[0].message.content.strip()
        # Strip markdown code fences if the model adds them
        cmd = raw.replace("```bash", "").replace("```sh", "").replace("```", "").strip()
        return cmd if cmd else None
    except Exception as e:
        print(f"[ERROR] AI API call failed: {e}")
        return None

# ---------------- SSH CONNECTION ----------------
def make_ssh_client() -> paramiko.SSHClient:
    """Create and return a connected SSHClient using known_hosts or key/password."""
    ssh = paramiko.SSHClient()

    # Use known_hosts — never auto-accept unknown keys
    known_hosts = Path.home() / ".ssh" / "known_hosts"
    if known_hosts.exists():
        ssh.load_host_keys(str(known_hosts))
    ssh.set_missing_host_key_policy(paramiko.RejectPolicy())

    connect_kwargs: dict = {"username": USER, "timeout": 10}
    if KEY_PATH:
        connect_kwargs["key_filename"] = KEY_PATH
    else:
        connect_kwargs["password"] = PASSWORD

    ssh.connect(HOST, **connect_kwargs)
    return ssh

# Global persistent SSH connection
_ssh_client: paramiko.SSHClient | None = None

def get_ssh() -> paramiko.SSHClient:
    """Return a live SSH connection, reconnecting if needed."""
    global _ssh_client
    try:
        if _ssh_client and _ssh_client.get_transport() and _ssh_client.get_transport().is_active():
            return _ssh_client
    except Exception:
        pass
    _ssh_client = make_ssh_client()
    return _ssh_client

# ---------------- SSH EXEC ----------------
def run_ssh(cmd: str) -> tuple[str, bool]:
    """
    Execute a command over SSH.
    Returns (output: str, success: bool).
    """
    try:
        ssh = get_ssh()
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=30)
        out = stdout.read().decode(errors="replace").strip()
        err = stderr.read().decode(errors="replace").strip()
        exit_code = stdout.channel.recv_exit_status()

        if exit_code == 0:
            return out or "(command completed, no output)", True
        else:
            return err or out or f"Command exited with code {exit_code}", False

    except Exception as e:
        # Force reconnect next time
        global _ssh_client
        _ssh_client = None
        return f"SSH error: {e}", False

# ---------------- HOME DIR DETECTION ----------------
def fetch_home_dir() -> str:
    """Ask the remote shell for the actual home directory."""
    try:
        output, ok = run_ssh("echo $HOME")
        if ok and output.startswith("/"):
            return output.strip()
    except Exception:
        pass
    return "/home/" + (USER or "user")

# ---------------- DIRECTORY TRACKING ----------------
def update_directory(cmd: str, current_dir: str) -> str:
    """
    Parse a cd command and return the new directory.
    Only called when the command starts with 'cd'.
    """
    cmd = cmd.strip()
    if not cmd.startswith("cd"):
        return current_dir

    try:
        tokens = shlex.split(cmd)
    except ValueError:
        return current_dir

    if len(tokens) < 2:
        return current_dir  # bare 'cd' — can't resolve without remote shell

    path = tokens[1]

    if path == "-":
        return current_dir  # cd - requires shell state; leave unchanged

    if path == "~" or path.startswith("~/"):
        home = fetch_home_dir()
        return home if path == "~" else home + "/" + path[2:]

    if path == "..":
        parts = current_dir.rstrip("/").split("/")
        return "/".join(parts[:-1]) or "/"

    if path.startswith("/"):
        return path

    return current_dir.rstrip("/") + "/" + path

# ---------------- MAIN LOOP ----------------
def main() -> None:
    print("DevOps AI Agent\n")
    print(f"Connecting to {HOST} as {USER}...")

    try:
        get_ssh()
        print("SSH connected.\n")
    except Exception as e:
        print(f"[FATAL] Could not connect to SSH host: {e}")
        return

    current_dir = fetch_home_dir()
    print(f"Working directory: {current_dir}\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        if user_input.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        # Step 1: Task detection
        cmd = detect_task(user_input)
        source = "TASK"

        # Step 2: AI fallback
        if not cmd:
            print("(asking AI...)")
            cmd = get_ai_command(user_input)
            source = "AI"

        if not cmd:
            print("[ERROR] Could not generate a command. Please try again.\n")
            continue

        print(f"\nSource  : {source}")
        print(f"Command : {cmd}")

        # Step 3: Safety check on AI/task command
        safe, reason = is_safe(cmd)
        if not safe:
            print(f"[BLOCKED] {reason}\n")
            continue

        # Step 4: Human approval gate
        final_cmd = None
        while True:
            try:
                action = input("\nRun this? [yes / no / edit: <cmd>] : ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye!")
                return

            if action.lower() in ("yes", "y"):
                final_cmd = cmd
                break

            if action.lower() in ("no", "n"):
                print("Cancelled.\n")
                break

            if action.lower().startswith("edit:"):
                edited = action[5:].strip()
                if not edited:
                    print("[WARN] Empty edit — ignoring.")
                    continue
                # Re-run safety check on the edited command too
                safe2, reason2 = is_safe(edited)
                if not safe2:
                    print(f"[BLOCKED] Edited command is unsafe: {reason2}")
                    continue
                final_cmd = edited
                break

            print("[WARN] Type yes, no, or edit: <command>")

        if not final_cmd:
            continue

        # Step 5: Execute with directory context
        full_cmd = f"cd {shlex.quote(current_dir)} && {final_cmd}"
        print(f"\nDirectory : {current_dir}")
        print(f"Executing : {full_cmd}\n")

        output, success = run_ssh(full_cmd)

        # Step 6: Update directory only on successful cd
        if success and final_cmd.strip().startswith("cd"):
            current_dir = update_directory(final_cmd, current_dir)

        status = "Output" if success else "Error"
        print(f"{status}:\n{output}\n")

if __name__ == "__main__":
    main()