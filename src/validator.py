import yaml
from typing import Tuple, Dict, Any, Optional

REQUIRED_SECTIONS = ["app", "server", "features"]

def validate_yaml_content(raw_content: str) -> Tuple[bool, Optional[Dict[str, Any]], str]:
    """
    Ham YAML metnini doğrular.
    Dönüş: (geçerli_mi, ayrıştırılmış_sözlük, mesaj)
    """
    if not raw_content or not raw_content.strip():
        return False, None, "Konfigürasyon dosyası boş."

    try:
        parsed = yaml.safe_load(raw_content)
    except yaml.YAMLError as e:
        return False, None, f"YAML sözdizimi hatası: {e}"

    if not isinstance(parsed, dict):
        return False, None, "Kök yapı bir sözlük (key-value) olmalıdır."

    missing = [sec for sec in REQUIRED_SECTIONS if sec not in parsed]
    if missing:
        return False, None, f"Eksik zorunlu bölümler: {', '.join(missing)}"

    return True, parsed, "Konfigürasyon geçerli."