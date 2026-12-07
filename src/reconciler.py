import os
import yaml
from pathlib import Path
from typing import Dict, Any

from src.watcher import sync_repo_and_get_commit
from src.validator import validate_yaml_content
from src.differ import compute_diff, has_drift
from src.logger import log_event

DESIRED_PATH = Path("desired_state/config.yaml")
TARGET_PATH = Path("target_env/config.yaml")

class ReconciliationState:
    status: str = "INITIALIZING"
    last_commit: str = "-"
    last_commit_msg: str = "-"
    last_sync_time: str = "-"
    last_diff: Dict[str, Any] = {}
    error_message: str = ""

state = ReconciliationState()

def atomic_write(target: Path, content: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target.with_suffix(".tmp")
    tmp_path.write_text(content, encoding="utf-8")
    os.replace(tmp_path, target)

def reconcile_once() -> Dict[str, Any]:
    commit_hash, commit_msg = sync_repo_and_get_commit()
    state.last_commit = commit_hash[:7] if len(commit_hash) >= 7 else commit_hash
    state.last_commit_msg = commit_msg

    if not DESIRED_PATH.exists():
        state.status = "ERROR"
        state.error_message = "desired_state/config.yaml bulunamadı."
        log_event("ERROR", commit_hash, state.error_message)
        return {"status": state.status, "error": state.error_message}

    raw_desired = DESIRED_PATH.read_text(encoding="utf-8")
    is_valid, desired_dict, val_msg = validate_yaml_content(raw_desired)

    if not is_valid:
        state.status = "SYNC_ERROR"
        state.error_message = val_msg
        log_event("SYNC_ERROR", commit_hash, val_msg)
        return {"status": state.status, "error": val_msg}

    actual_dict = {}
    if TARGET_PATH.exists():
        try:
            actual_dict = yaml.safe_load(TARGET_PATH.read_text(encoding="utf-8")) or {}
            if not isinstance(actual_dict, dict):
                actual_dict = {}
        except yaml.YAMLError:
            actual_dict = {}

    diff = compute_diff(desired_dict, actual_dict)

    if has_drift(diff):
        atomic_write(TARGET_PATH, raw_desired)
        state.status = "SYNCED"
        state.error_message = ""
        state.last_diff = diff
        entry = log_event("SYNCED", commit_hash, "Fark tespit edildi ve hedef ortam eşitlendi.", diff)
        state.last_sync_time = entry["timestamp"]
    else:
        state.status = "SYNCED"
        state.error_message = ""

    return {
        "status": state.status,
        "commit": state.last_commit,
        "commit_msg": state.last_commit_msg,
        "last_sync": state.last_sync_time,
        "last_diff": state.last_diff,
        "error": state.error_message
    }