import re
from openai import AzureOpenAI
from config import (
    AZURE_API_KEY,
    AZURE_ENDPOINT,
    AZURE_DEPLOYMENT,
    AZURE_API_VERSION,
)
from prompt_loader import load_system_prompt, is_oracle_request
from safety import is_safe


# ✅ Azure OpenAI Client
client = AzureOpenAI(
    api_key=AZURE_API_KEY,
    azure_endpoint=AZURE_ENDPOINT,
    api_version=AZURE_API_VERSION,
)

# Oracle state
_oracle_history = []
_oracle_active = False


def _extract_bash_commands(text: str) -> list[str]:
    cmds = []
    for block in re.findall(r"```bash\n(.*?)```", text, re.DOTALL):
        for line in block.strip().splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                cmds.append(line)
    return cmds


def get_ai_command(user_input: str) -> tuple[str | None, bool]:
    global _oracle_active

    try:
        # ✅ Select correct prompt
        system_prompt = load_system_prompt(user_input)

        response = client.chat.completions.create(
            model=AZURE_DEPLOYMENT,   # ✅ FIXED
            max_tokens=300,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input},
            ],
        )

        raw = response.choices[0].message.content.strip()

        # remove markdown
        cmd = (
            raw.replace("```bash", "")
               .replace("```", "")
               .replace("sh", "")
               .strip()
        )

        return cmd if cmd else None, _oracle_active

    except Exception as e:
        print(f"[ERROR] AI API call failed: {e}")   # ✅ FIXED (shows real error)
        return None, False