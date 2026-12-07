from typing import Dict, Any

def compute_diff(desired: Dict[str, Any], actual: Dict[str, Any], prefix: str = "") -> Dict[str, Any]:
    """
    İki sözlüğü özyinelemeli (recursive) olarak karşılaştırır.
    Dönüş: {'added': {}, 'removed': {}, 'modified': {}}
    """
    diff = {"added": {}, "removed": {}, "modified": {}}
    actual = actual or {}

    all_keys = set(desired.keys()) | set(actual.keys())

    for key in sorted(all_keys):
        full_key = f"{prefix}.{key}" if prefix else str(key)

        if key not in actual:
            diff["added"][full_key] = desired[key]
        elif key not in desired:
            diff["removed"][full_key] = actual[key]
        else:
            val_d = desired[key]
            val_a = actual[key]
            if isinstance(val_d, dict) and isinstance(val_a, dict):
                nested = compute_diff(val_d, val_a, full_key)
                diff["added"].update(nested["added"])
                diff["removed"].update(nested["removed"])
                diff["modified"].update(nested["modified"])
            elif val_d != val_a:
                diff["modified"][full_key] = {"old": val_a, "new": val_d}

    return diff

def has_drift(diff_result: Dict[str, Any]) -> bool:
    return bool(diff_result["added"] or diff_result["removed"] or diff_result["modified"])