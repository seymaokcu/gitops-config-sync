import subprocess
from pathlib import Path
from typing import Tuple


def run_git_command(args: list[str], cwd: Path) -> Tuple[bool, str]:
    try:
        result = subprocess.run(
            ["git"] + args,
            cwd=str(cwd.resolve()),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20
        )
        output = result.stdout.strip() or result.stderr.strip()
        return result.returncode == 0, output
    except Exception as e:
        return False, str(e)


def sync_repo_and_get_commit(repo_path: Path = Path(".")) -> Tuple[str, str]:
    """
    Uzak repo varsa değişiklikleri çeker ve güncel commit hash ile mesajını döndürür.
    """
    resolved_path = repo_path.resolve()
    if not (resolved_path / ".git").exists():
        return "no-git", "Henüz git init yapılmadı"

    has_remote, remotes = run_git_command(["remote"], resolved_path)
    if has_remote and remotes:
        ok_pull, pull_out = run_git_command(["pull", "origin", "main"], resolved_path)
        if not ok_pull:
            print(f"[WATCHER UYARI] git pull basarisiz: {pull_out}")

    ok_hash, commit_hash = run_git_command(["rev-parse", "--short", "HEAD"], resolved_path)
    ok_msg, commit_msg = run_git_command(["log", "-1", "--pretty=%s"], resolved_path)

    if not ok_hash:
        return "no-commit", "Henüz commit yok"

    return commit_hash, commit_msg if ok_msg else ""