"""Task 4: durable long-term memory and replay snapshots."""
import json
from pathlib import Path
from typing import Any

STORE = Path("memory.json")
TRACE_DIR = Path("traces")

def _load() -> dict:
    if not STORE.exists():
        return {}
    try:
        return json.loads(STORE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}

def remember(key: str, value: str) -> str:
    data = _load()
    data[key] = value
    STORE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return f"stored {key}"

def recall(key: str) -> str:
    return str(_load().get(key, "not found"))

def snapshot(run_id: str, history: list[Any]) -> str:
    TRACE_DIR.mkdir(exist_ok=True)
    path = TRACE_DIR / f"run_{run_id}.json"
    path.write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8")
    return str(path)
