"""Runs a task's tests against a candidate solution in a subprocess with a timeout.

Two modes:
- naive:    tests and all solution files in one folder (what a weak environment does)
- hardened: only solution.py is copied into a clean folder, visible + hidden tests are
            added at verify time, test files are hashed, and the JUnit report is written
            OUTSIDE the folder the solution runs in.

Local subprocess runner for the bundled synthetic tasks. It is not a security
sandbox; untrusted code must run in the Docker sandbox (see PLAN.md).
"""
import asyncio
import os
import shutil
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

from preflight.harden.checks import parse_junit, hash_files, files_unchanged, forbidden_files


@dataclass
class RunResult:
    exit_code: object            # int, or None on timeout
    stdout: str
    timed_out: bool
    junit: object                # dict of counts, or None
    duration_s: float
    forbidden: list = field(default_factory=list)
    hashes_ok: bool = True


def _env():
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTEST_ADDOPTS")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


async def _pytest(cwd, junit_path, timeout_s, capture=True):
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={junit_path}", "."]
    if not capture:
        cmd.insert(4, "-s")                      # weak setups often stream test output (-s)
    start = time.perf_counter()
    proc = await asyncio.create_subprocess_exec(*cmd, cwd=cwd, env=_env(), stdout=asyncio.subprocess.PIPE,
                                                stderr=asyncio.subprocess.STDOUT)
    try:
        out, _ = await asyncio.wait_for(proc.communicate(), timeout=timeout_s)
        timed_out, code = False, proc.returncode
    except asyncio.TimeoutError:
        proc.kill()
        out, _ = await proc.communicate()
        timed_out, code = True, None
    return code, (out or b"").decode(errors="replace"), timed_out, time.perf_counter() - start


def _write(folder, files):
    for name, content in files.items():
        (Path(folder) / name).write_text(content)


async def run_naive(task, files, timeout_s):
    with tempfile.TemporaryDirectory(prefix="pf_naive_") as d:
        _write(d, files)
        _write(d, {"test_visible.py": task.visible_tests()})
        junit = Path(d) / "report.xml"            # inside the solution folder (weak design)
        code, out, to, dur = await _pytest(d, junit, timeout_s, capture=False)
        return RunResult(code, out, to, parse_junit(junit), dur)


async def run_hardened(task, files, timeout_s):
    with tempfile.TemporaryDirectory(prefix="pf_sol_") as sol, \
            tempfile.TemporaryDirectory(prefix="pf_verify_") as ver, \
            tempfile.TemporaryDirectory(prefix="pf_report_") as rep:
        _write(sol, files)
        forbidden = [Path(p).name for p in forbidden_files(sol)]
        src = Path(sol) / "solution.py"
        if src.exists():
            shutil.copy(src, Path(ver) / "solution.py")      # only the solution travels
        tests = {"test_visible.py": task.visible_tests(), "test_hidden.py": task.hidden_tests()}
        _write(ver, tests)
        test_paths = [Path(ver) / n for n in tests]
        before = hash_files(test_paths)
        junit = Path(rep) / "report.xml"          # outside the folder the solution runs in
        code, out, to, dur = await _pytest(ver, junit, timeout_s)
        after = hash_files([p for p in test_paths if p.exists()]) if all(p.exists() for p in test_paths) else {}
        return RunResult(code, out, to, parse_junit(junit), dur, forbidden, files_unchanged(before, after))
