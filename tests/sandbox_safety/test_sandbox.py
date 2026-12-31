"""The sandbox: each command runs in a new, locked-down container. Skipped when Docker is not running."""
import subprocess

import pytest

from preflight.sandbox import run_in_sandbox

pytestmark = pytest.mark.usefixtures("sandbox_image")

LOOK_INSIDE = """
import os
status = dict(line.split(":", 1) for line in open("/proc/self/status"))
print("user id", os.getuid())
print("extra powers", int(status["CapEff"], 16) | int(status["CapBnd"], 16))
print("no new privileges", int(status["NoNewPrivs"]))
for limit in ("memory.max", "cpu.max", "pids.max"):
    print(limit, open("/sys/fs/cgroup/" + limit).read().strip())
"""


def test_returns_output_and_exit_code():
    result = run_in_sandbox(["python", "-c", "print('hello'); raise SystemExit(3)"])
    assert (result.exit_code, result.stdout, result.timed_out) == (3, "hello\n", False)


def test_container_is_locked_down():
    result = run_in_sandbox(["python", "-c", LOOK_INSIDE])
    assert result.stdout.splitlines() == [
        "user id 1000", "extra powers 0", "no new privileges 1",
        "memory.max 1073741824", "cpu.max 100000 100000", "pids.max 256"]


def test_no_internet():
    result = run_in_sandbox(["python", "-c", "import socket; socket.create_connection(('1.1.1.1', 443), timeout=3)"])
    assert result.exit_code == 1 and "Network is unreachable" in result.stdout


def test_work_folder_is_visible_inside(tmp_path):
    tmp_path.chmod(0o755)                         # on Linux, pytest folders are closed to other users
    (tmp_path / "note.txt").write_text("hi")
    assert run_in_sandbox(["cat", "note.txt"], work_dir=tmp_path).stdout == "hi"


def test_timeout_kills_and_removes_the_container():
    result = run_in_sandbox(["python", "-u", "-c", "print('started'); import time; time.sleep(60)"], timeout_s=6)
    assert result.timed_out and result.exit_code is None
    assert result.stdout == "started\n"           # it was really running when the time ended
    left = subprocess.run(["docker", "ps", "-aq", "--filter", f"name={result.container}"],
                          capture_output=True, text=True, check=True)
    assert left.stdout == ""


def test_docker_problem_is_an_error_not_a_result(tmp_path):
    with pytest.raises(RuntimeError):
        run_in_sandbox(["true"], work_dir=tmp_path / "missing")
    with pytest.raises(RuntimeError, match="Docker problem"):
        run_in_sandbox(["true"], image="NOT-A-VALID-NAME")


def test_read_only_work_folder_cannot_be_changed(tmp_path):
    test_file = tmp_path / "test_rules.py"
    test_file.write_text("original")
    tmp_path.chmod(0o777)                         # everybody may write here, so only read_only can stop it
    test_file.chmod(0o666)
    result = run_in_sandbox(["sh", "-c", "echo changed > test_rules.py"], work_dir=tmp_path, read_only=True)
    assert result.exit_code != 0 and "Read-only file system" in result.stdout
    assert test_file.read_text() == "original"
