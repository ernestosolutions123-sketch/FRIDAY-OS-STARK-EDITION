import json
from pathlib import Path

MEMORY_FILE = Path(__file__).resolve().parent.parent / "data" / "conversation.json"

def load_history():
    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not MEMORY_FILE.exists():
        return []
    try:
        data = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []

def save_history(history):
    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    MEMORY_FILE.write_text(
        json.dumps(history, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

def add_message(role, content, history=None):
    if history is None:
        history = load_history()
    history.append({"role": role, "content": content})
    save_history(history)
    return history

def clear_history():
    save_history([])
