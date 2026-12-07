import subprocess
from pathlib import Path
from typing import Tuple

def run_git_command(args: list[str], cwd: Path) -> Tuple[bool, str]:
    try:
        result = subprocess.run(
            ["git"] + args,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.returncode == 0, result.stdout.strip() or result.stderr.strip()
    except Exception as e:
        return False, str(e)

def sync_repo_and_get_commit(repo_path: Path = Path(".")) -> Tuple[str, str]:
    """
    Uzak repo varsa değişiklikleri çeker ve güncel commit hash ile mesajını döndürür.
    """
    if not (repo_path / ".git").exists():
        return "no-git", "Henüz git init yapılmadı"

    has_remote, remotes = run_git_command(["remote"], repo_path)
    if has_remote and remotes:
        run_git_command(["pull", "--rebase"], repo_path)

    ok_hash, commit_hash = run_git_command(["rev-parse", "HEAD"], repo_path)
    ok_msg, commit_msg = run_git_command(["log", "-1", "--pretty=%s"], repo_path)

    if not ok_hash:
        return "no-commit", "Henüz commit yok"

    return commit_hash, commit_msg if ok_msg else ""