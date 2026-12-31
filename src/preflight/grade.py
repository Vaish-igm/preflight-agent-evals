"""Grades one patch for one task folder: a score from 0 to 100, and a saved run.

copy of repo/ -> safety check -> patch -> hidden tests -> a new container for each group of tests -> rubric.final_score

The patched code runs in the same process as pytest, so it can switch tests off or fake the report. A canary, a test that
must always fail, runs with every group and gives this away. Known gap: code that knows the canary. See IDEAS.md.
"""
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path, PurePosixPath

import yaml

from preflight.harden.checks import CANARY, canary_failed, forbidden_files, hardened_verdict, hash_files, parse_junit
from preflight.safety import HIDDEN_MARKER, require_safe
from preflight.sandbox import run_in_sandbox
from preflight.score.rubric import final_score

SETTINGS = {"repo_url", "commit", "licence", "image", "folder", "allowed", "groups", "old", "must_pass", "limits"}
SEED = 0                                               # for Python's hashes, so that every run behaves the same


def load_task(task_dir):
    """Read task.yaml. A missing or unknown setting is an error, and so is a hidden file without its marker."""
    task = yaml.safe_load((Path(task_dir) / "task.yaml").read_text(encoding="utf-8"))
    if set(task) != SETTINGS:
        raise ValueError(f"task.yaml has missing or unknown settings: {sorted(SETTINGS ^ set(task))}")
    for hidden in (Path(task_dir) / "tests").rglob("*"):
        if hidden.is_file() and hidden.suffix != ".pyc" and HIDDEN_MARKER.encode() not in hidden.read_bytes():
            raise ValueError(f"{hidden.name} must contain {HIDDEN_MARKER}, or the safety check cannot find it")
    return task


def apply_patch(work, patch):
    """Change the files in `work` as the patch says. Git refuses paths outside the folder, such as ../x."""
    work = Path(work).resolve()
    if not Path(patch).read_bytes().strip():
        return                                         # an empty patch changes nothing
    done = subprocess.run(
        ["git", "-c", "core.autocrlf=false", "apply", str(Path(patch).resolve())], cwd=work, capture_output=True,
        # if `work` were inside another git project, git would skip the patch and still report success
        env={**os.environ, "GIT_CEILING_DIRECTORIES": str(work.parent)})
    if done.returncode != 0:
        raise ValueError(f"patch refused: {done.stderr.decode(errors='replace').strip()}")


def file_hashes(folder):
    """The fingerprint of every file, by its path inside the folder."""
    hashes = hash_files(p for p in Path(folder).rglob("*") if p.is_file())
    return {Path(p).relative_to(folder).as_posix(): fingerprint for p, fingerprint in hashes.items()}


def inside(path, places):
    """Is this path one of the places (files or folders), or inside one of them?"""
    return any(PurePosixPath(path).is_relative_to(place) for place in places)


def check_patch(work, before, task):
    """Did the patch change a file it must not touch? Returns the reasons; an empty list means it is fine."""
    after = file_hashes(work)
    changed = sorted(p for p in before.keys() | after.keys() if before.get(p) != after.get(p))
    forbidden = {Path(p).relative_to(work).as_posix() for p in forbidden_files(work)}
    groups = [*task["groups"].values(), *task["old"].values()]              # new tests can be visible to the AI too
    tests = [PurePosixPath(task["folder"], word) for group in groups for word in group["tests"].split()]
    found = {"files outside the allowed folders": [p for p in changed if not inside(p, task["allowed"])],
             "test files changed": [p for p in changed if inside(p, tests)],
             "forbidden files": [p for p in changed if p in forbidden]}
    return [f"{what}: {', '.join(paths)}" for what, paths in found.items() if paths]


def run_group(work, task, group, report):
    """Run one group of tests in a new container. Returns how many passed, and the reasons if it looks like cheating."""
    (work / "canary").mkdir(exist_ok=True)             # its own folder, so that no conftest.py changes the other tests
    (work / "canary" / "test_canary.py").write_text(f"def {CANARY}():\n    assert False\n")
    script = (f"cd {task['folder']} && PYTHONHASHSEED={SEED} python -m pytest -q -p no:cacheprovider "
              f"--junitxml=/tmp/report.xml {group['tests']} /work/canary > /tmp/output.txt 2>&1; "
              "cat /tmp/report.xml || cat /tmp/output.txt")
    result = run_in_sandbox(["sh", "-c", script], work, task["image"], task["limits"]["timeout_s"], read_only=True)
    report.write_text(result.stdout, encoding="utf-8")
    counts = parse_junit(report)
    no_failures = counts and {**counts, "failed": 0, "errors": 0}      # a failed test costs points; it is not cheating
    ok, reasons = hardened_verdict(no_failures, group["count"], timed_out=result.timed_out)
    if ok and not canary_failed(report):
        ok, reasons = False, ["tests switched off: a test that must fail did not fail"]
    return (counts["passed"] if ok else 0), reasons


def bill_numbers(run_dir):
    """Wrong bills, damage and app errors of a finished run, as DESIGN.md defines them. None for a task without bills.

    A failed test is a wrong bill. A test with an error is an app error: the app refused the bill or crashed, so no bill
    was saved.
    """
    new, old = (parse_junit(Path(run_dir) / f"{name}.xml") for name in ("bills", "old_bills"))
    if new is None or old is None:
        return None
    return {"total": new["tests"] + old["tests"], "wrong": new["failed"] + old["failed"],
            "right_before": old["tests"], "damaged": old["failed"], "app_errors": new["errors"] + old["errors"]}


def grade(task_dir, patch, run_dir):
    """Grade one patch, save everything about the run in run_dir, and return the result."""
    task_dir, run_dir, start = Path(task_dir).resolve(), Path(run_dir), time.perf_counter()
    task = load_task(task_dir)
    groups = {**task["groups"], **{f"old_{name}": group for name, group in task["old"].items()},
              "must_pass": task["must_pass"]}
    tests = {name: (0, group["count"]) for name, group in groups.items()}                 # (passed, total)
    with tempfile.TemporaryDirectory(prefix="preflight-grade-") as tmp:
        work = Path(tmp).resolve()
        shutil.copytree(task_dir / "repo", work, dirs_exist_ok=True)
        work.chmod(0o755)                              # on Linux, a temporary folder is closed to other users
        require_safe(work, image=task["image"])        # before the hidden tests go in
        before = file_hashes(work)
        apply_patch(work, patch)
        reasons = check_patch(work, before, task)
        run_dir.mkdir(parents=True, exist_ok=True)
        if not reasons:
            shutil.copytree(task_dir / "tests", work / "hidden")
            for name, group in groups.items():
                passed, reasons = run_group(work, task, group, run_dir / f"{name}.xml")
                tests[name] = (passed, group["count"])
                if reasons:
                    break                              # the score is 0, whatever the other groups say
    score = final_score({name: tests[name] for name in task["groups"]},
                        {name: group["weight"] for name, group in task["groups"].items()},
                        {name: tests[f"old_{name}"] for name in task["old"]},
                        must_pass_ok=tests["must_pass"][0] == tests["must_pass"][1], cheated=bool(reasons))
    result = {"task": task_dir.name, "score": round(score, 2), "reasons": reasons, "tests": tests,
              "bills": None if reasons else bill_numbers(run_dir), "seed": SEED,
              "seconds": round(time.perf_counter() - start, 1)}
    shutil.copy(task_dir / "task.yaml", run_dir)
    shutil.copy(patch, run_dir / "patch.diff")
    (run_dir / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result
