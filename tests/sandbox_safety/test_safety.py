"""The safety check: one clean container may start, three leaky ones may not."""
import subprocess

import pytest

from preflight import safety, sandbox
from preflight.sandbox import SandboxResult

MADE_UP_KEY = "sk-" + "made-up-" * 4              # not a real key


@pytest.fixture
def work(tmp_path):
    """A work folder with only what the AI may see."""
    tmp_path.chmod(0o755)                         # on Linux, pytest folders are closed to other users
    (tmp_path / "prompt.md").write_text("Fix the tax rate.")
    return tmp_path


def test_clean_container_is_accepted(sandbox_image, work):
    safety.require_safe(work)


def test_leaky_internet_is_refused(sandbox_image, work, monkeypatch):
    monkeypatch.setattr(sandbox, "NETWORK", "bridge")
    with pytest.raises(RuntimeError, match="internet"):
        safety.require_safe(work)


def test_leaky_key_is_refused_without_showing_it(sandbox_image, work):
    leaky = "preflight-test-leaky-key"
    dockerfile = f"FROM {sandbox_image}\nENV MODEL_API_KEY={MADE_UP_KEY}\nRUN echo {MADE_UP_KEY} > ~/notes.txt\n"
    subprocess.run(["docker", "build", "-q", "-t", leaky, "-"], input=dockerfile.encode(), capture_output=True, check=True)
    try:
        with pytest.raises(RuntimeError) as refused:
            safety.require_safe(work, image=leaky)
    finally:
        subprocess.run(["docker", "rmi", leaky], capture_output=True)
    message = str(refused.value)
    assert "MODEL_API_KEY" in message and "/home/agent/notes.txt" in message
    assert MADE_UP_KEY not in message             # the place, never the value


def test_leaky_hidden_test_is_refused(sandbox_image, work):
    (work / "test_rules.py").write_text(f"# {safety.HIDDEN_MARKER}\n")
    (work / ".git").mkdir()
    with pytest.raises(RuntimeError) as refused:
        safety.require_safe(work)
    assert "/work/test_rules.py" in str(refused.value) and "/work/.git" in str(refused.value)


def test_crashed_check_counts_as_failed(monkeypatch, capsys):
    def broken():
        raise ValueError(MADE_UP_KEY)
    monkeypatch.setattr(safety, "check_internet", lambda: [])
    monkeypatch.setattr(safety, "check_hidden_tests", lambda: [])
    monkeypatch.setattr(safety, "check_keys", broken)
    assert safety.main() == 1
    printed = capsys.readouterr().out
    assert "ValueError" in printed and MADE_UP_KEY not in printed


@pytest.mark.parametrize("exit_code, output", [(None, ""), (137, ""), (1, "SAFE"), (0, ""), (0, "something else")])
def test_anything_but_a_clear_yes_is_refused(monkeypatch, exit_code, output):
    result = SandboxResult(exit_code, output, exit_code is None, "fake")
    monkeypatch.setattr(sandbox, "run_in_sandbox", lambda *args, **kwargs: result)
    with pytest.raises(RuntimeError):
        safety.require_safe()


@pytest.mark.parametrize("text, is_key", [
    ("GEMINI_API_KEY=abcd1234efgh", True), ("db_password: hunter2hunter2", True), (MADE_UP_KEY, True),
    ("-----BEGIN OPENSSH PRIVATE KEY-----", True), ("AQ." + "made-up_" * 5, True),
    ("GPG_KEY=A035C8C19219BA821ECEA86B64E628F8D684696D", False),      # public, part of the Python image
    ("PATH=/usr/local/bin:/usr/bin", False), ("API_KEY=", False),
])
def test_key_like_text(text, is_key):
    assert bool(safety.KEY_LIKE.search(text)) == is_key
