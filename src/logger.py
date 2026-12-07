import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

LOG_FILE = Path("logs/audit.log")

def log_event(status: str, commit_hash: str, message: str, diff_details: Dict[str, Any] = None) -> Dict[str, Any]:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": status,
        "commit": commit_hash[:7] if commit_hash else "local",
        "message": message,
        "diff": diff_details or {}
    }
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry

def get_recent_logs(limit: int = 15) -> List[Dict[str, Any]]:
    if not LOG_FILE.exists():
        return []
    lines = LOG_FILE.read_text(encoding="utf-8").strip().splitlines()
    entries = []
    for line in reversed(lines[-limit:]):
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return entries