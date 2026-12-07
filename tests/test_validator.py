from src.validator import validate_yaml_content

def test_valid_yaml():
    sample = """
    app:
      name: "demo"
    server:
      port: 8080
    features:
      maintenance_mode: false
    """
    is_valid, data, msg = validate_yaml_content(sample)
    assert is_valid is True
    assert data["server"]["port"] == 8080

def test_invalid_yaml_syntax():
    broken = "app:\n  name: 'demo\n  broken: [unclosed"
    is_valid, data, msg = validate_yaml_content(broken)
    assert is_valid is False
    assert "sözdizimi hatası" in msg

def test_missing_required_section():
    incomplete = """
    app:
      name: "demo"
    """
    is_valid, data, msg = validate_yaml_content(incomplete)
    assert is_valid is False
    assert "Eksik zorunlu bölümler" in msg