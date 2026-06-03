import re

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
        "command": "ls -lah",
    },
}

# Patterns that signal "create an empty file" intent
_CREATE_FILE_PATTERNS = [
    r"create\s+(?:a\s+)?(?:new\s+)?file\s+(?:name[d]?\s+(?:as\s+)?)?([^\s]+)",
    r"make\s+(?:a\s+)?(?:new\s+)?file\s+(?:called\s+|named\s+)?([^\s]+)",
    r"touch\s+([^\s]+)",
    r"new\s+file\s+(?:called\s+|named\s+)?([^\s]+)",
]


def _extract_filename(user_input: str) -> str | None:
    """Try to pull a filename out of a create-file request."""
    for pattern in _CREATE_FILE_PATTERNS:
        match = re.search(pattern, user_input, re.IGNORECASE)
        if match:
            filename = match.group(1).strip().strip("'\"")
            # Basic sanity: no path separators or shell metacharacters
            if filename and "/" not in filename and not any(c in filename for c in "&|;`$()"):
                return filename
    return None


def detect_task(user_input: str) -> str | None:
    """Return a hardcoded command if the user input matches a known task keyword."""
    lower = user_input.lower()

    # Dynamic: create file with extracted name
    if any(kw in lower for kw in ["create file", "make file", "new file", "touch "]):
        filename = _extract_filename(user_input)
        if filename:
            return f"touch {filename}"

    # Static keyword tasks
    for task in TASKS.values():
        for keyword in task["keywords"]:
            if keyword in lower:
                return task["command"]

    return None