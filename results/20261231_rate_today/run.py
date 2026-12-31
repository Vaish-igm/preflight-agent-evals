"""Run test_rate_today.py against a copy of the original app: no network, no changes to the task folder."""
import shutil, sys, tempfile
from pathlib import Path

from preflight.sandbox import run_in_sandbox

run = Path(__file__).parent
with tempfile.TemporaryDirectory(prefix="preflight-app-") as tmp:
    shutil.copytree("tasks/01_rule_change/repo", tmp, dirs_exist_ok=True)
    shutil.copy(run / "test_rate_today.py", Path(tmp) / "backend/tests/api")
    script = "cd backend && python -m pytest tests/api/test_rate_today.py -q -rP -p no:cacheprovider --tb=short -W ignore"
    result = run_in_sandbox(["sh", "-c", script], tmp, "preflight-billing", 100)
(run / "output.txt").write_text(result.stdout, encoding="utf-8")
seen = [line[7:] for line in result.stdout.splitlines() if line.startswith("RESULT")]
print("\n".join(sorted(dict.fromkeys(seen))))
print("\n".join(line[:300] for line in result.stdout.splitlines() if line.startswith(("FAILED", "ERROR", "E  "))))
print(result.stdout.strip().splitlines()[-1], "| exit", result.exit_code)
