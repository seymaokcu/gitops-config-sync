from pathlib import Path
from src import reconciler

def test_reconcile_self_healing(tmp_path, monkeypatch):
    desired_file = tmp_path / "desired.yaml"
    target_file = tmp_path / "target.yaml"

    desired_content = """
app:
  name: "test-app"
server:
  port: 8080
features:
  maintenance_mode: false
"""
    desired_file.write_text(desired_content, encoding="utf-8")
    target_file.write_text("server:\n  port: 1234\n", encoding="utf-8")

    monkeypatch.setattr(reconciler, "DESIRED_PATH", desired_file)
    monkeypatch.setattr(reconciler, "TARGET_PATH", target_file)

    result = reconciler.reconcile_once()
    assert result["status"] == "SYNCED"
    assert "port: 8080" in target_file.read_text(encoding="utf-8")