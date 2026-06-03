# from pathlib import Path
# from config import PROMPT_FILE


# def load_system_prompt(path: str = PROMPT_FILE) -> str:
#     """Load system prompt from prompt.md — required, no fallback."""
#     prompt_path = Path(path)

#     if not prompt_path.exists():
#         raise FileNotFoundError(
#             f"[FATAL] Prompt file '{path}' not found.\n"
#             f"Create '{path}' next to main.py and try again."
#         )

#     content = prompt_path.read_text(encoding="utf-8").strip()

#     if not content:
#         raise ValueError(
#             f"[FATAL] Prompt file '{path}' is empty.\n"
#             f"Add your system prompt to '{path}' and try again."
#         )

#     print(f"[INFO] Loaded system prompt from '{path}' ({len(content)} chars)")
#     return content



from pathlib import Path

# ── Prompt file paths ─────────────────────────────────────────────────────────

BASIC_PROMPT_FILE  = "prompt_basic_agent.md"
ORACLE_PROMPT_FILE = "prompt_oracle_install.md"

# ── Oracle intent keywords ─────────────────────────────────────────────────────
# Agar user input mein yeh koi bhi word ho → Oracle prompt load hoga

ORACLE_KEYWORDS = [
    "oracle",
    "install oracle",
    "deploy oracle",
    "oracle db",
    "oracle database",
    "oracle 19c",
    "install db",
    "deploy db",
    "setup db",
    "setup oracle",
    "configure oracle",
    "proddb",
    "silent install",
    "oracle installation",
]


def is_oracle_request(user_input: str) -> bool:
    """
    Returns True if the user's message is about Oracle DB installation.
    Case-insensitive keyword match.
    """
    lower = user_input.lower()
    return any(keyword in lower for keyword in ORACLE_KEYWORDS)


def load_prompt_file(path: str) -> str:
    """Load a prompt from a .md file. Raises if missing or empty."""
    prompt_path = Path(path)

    if not prompt_path.exists():
        raise FileNotFoundError(
            f"[FATAL] Prompt file '{path}' not found.\n"
            f"Make sure '{path}' exists next to main.py."
        )

    content = prompt_path.read_text(encoding="utf-8").strip()

    if not content:
        raise ValueError(
            f"[FATAL] Prompt file '{path}' is empty.\n"
            f"Add content to '{path}' and try again."
        )

    print(f"[INFO] Loaded prompt from '{path}' ({len(content)} chars)")
    return content


def load_system_prompt(user_input: str = "") -> str:
    """
    Smart prompt router:
    - Oracle install/deploy request → prompt_oracle_install.md
    - Everything else              → prompt_basic_agent.md
    """
    if user_input and is_oracle_request(user_input):
        print("[INFO] Oracle intent detected → loading prompt_oracle_install.md")
        return load_prompt_file(ORACLE_PROMPT_FILE)
    else:
        return load_prompt_file(BASIC_PROMPT_FILE)