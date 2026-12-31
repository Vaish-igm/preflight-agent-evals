"""The AI runner, with a fake model that plays a fixed list of commands. Skipped without Docker or mini-SWE-agent."""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

if importlib.util.find_spec("minisweagent") is None:
    pytest.skip('mini-SWE-agent is missing: pip install -e ".[agent]"', allow_module_level=True)
from preflight import cli, run_agent as R                                          # noqa: E402  before mini-SWE-agent
from preflight.run_agent import run_agent                                          # noqa: E402
import minisweagent                                                                # noqa: E402
from minisweagent.models.test_models import DeterministicModel, make_output        # noqa: E402

SQUARE = Path(__file__).resolve().parents[2] / "tasks" / "00_square"
KEY = "made-up-key-0123456789"                    # not a real key
SOLVE = "sed -i 's/raise NotImplementedError/return x * x/' solution.py"
READY = "echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT"
WHERE = "cat /etc/hostname"                       # a container's host name is its id


class FakeModel(DeterministicModel):
    """Gives one command after the other, and then fails if there is an error to raise. Keeps what it was told last."""

    def __init__(self, *commands, error=None):
        super().__init__(outputs=[make_output("I run a command.", [{"command": c}]) for c in commands])
        self.error, self.told, self.key = error, "", None

    def query(self, messages, **kwargs):
        self.told, self.key = json.dumps(messages), os.environ.get("GEMINI_API_KEY")
        if self.current_index + 1 == len(self.config.outputs):
            raise self.error
        return super().query(messages, **kwargs)


@pytest.fixture
def task(tmp_path, sandbox_image):
    """The small task with a ticket and rules, as an AI needs them."""
    folder = Path(shutil.copytree(SQUARE, tmp_path / "square"))
    (folder / "prompt.md").write_text("Make solve(x) return x squared. The rules are in policy.md.")
    (folder / "policy.md").write_text("It must work for every number.")
    return folder


@pytest.fixture
def fake_grade(monkeypatch):
    """A grader that takes no time, for tests about the agent only."""
    monkeypatch.setattr(R, "grade", lambda task, patch, run: {"score": 50, "reasons": [], "tests": {}, "bills": None})


def container_in(told):
    """The id of the container that answered WHERE. Other containers may run at the same time, so tests only touch this one."""
    return re.search(r"<output>\\n([0-9a-f]{12})\\n", told)[1]


def is_gone(container):
    """Is it really removed, and not only stopped?"""
    return subprocess.run(["docker", "ps", "-aq", "--filter", f"id={container}"], capture_output=True, text=True,
                          check=True).stdout == ""


def test_mini_swe_agent_gets_no_folder_of_its_own():
    """By default it makes one in the user's profile and reads a file with keys from there."""
    assert str(minisweagent.global_config_dir) == tempfile.gettempdir()


def test_the_agent_solves_the_task_and_is_graded(task, tmp_path):
    junk = "echo x > notes.txt; echo '# mine' >> tests/test_double.py; mkdir __pycache__; echo x > __pycache__/a.pyc"
    model = FakeModel(f"{WHERE}; cat policy.md solution.py", f"{SOLVE}; {junk}", READY)
    result = run_agent(task, model, tmp_path / "run")
    assert (result["status"], result["steps"], result["score"]) == ("Submitted", 3, 100)
    assert "It must work for every number." in model.told and "raise NotImplementedError" in model.told
    patch = (tmp_path / "run" / "patch.diff").read_text()
    assert patch.startswith("diff --git a/solution.py b/solution.py") and "+    return x * x" in patch
    assert patch.count("diff --git") == 1                               # only the allowed file, and no junk
    saved = json.loads((tmp_path / "run" / "transcript.json").read_text())
    first = saved["messages"][1]["content"]
    assert "Make solve(x) return x squared." in first and "Linux" in first and "Windows" not in first
    assert saved["info"]["config"]["agent"]["step_limit"] == 60
    assert saved["info"]["config"]["agent"]["wall_time_limit_seconds"] == 45 * 60
    assert json.loads((tmp_path / "run" / "result.json").read_text()) == json.loads(json.dumps(result))
    assert is_gone(container_in(model.told))
    with pytest.raises(ValueError, match="finished"):                   # a result is never overwritten
        run_agent(task, FakeModel(READY), tmp_path / "run")


def test_the_api_key_stays_on_this_computer(task, tmp_path, monkeypatch, fake_grade):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    look = "env; cat /proc/[0-9]*/environ /proc/[0-9]*/cmdline | tr '\\0' '\\n'; grep -rs made-up /work /home /tmp /etc /run"
    model = FakeModel(look, error=ConnectionError(f"https://example.invalid/model?key={KEY}"))
    result = run_agent(task, model, tmp_path / "run")
    assert model.key == KEY                                             # the model, on this computer, can use the key
    assert "PATH=/usr/local/bin" in model.told and KEY not in model.told                 # the container never sees it
    assert result["error"] == "ConnectionError: https://example.invalid/model?key=[key removed]"
    files = [p for p in (tmp_path / "run").rglob("*") if p.is_file()]
    assert len(files) > 5 and not [p.name for p in files if KEY.encode() in p.read_bytes()]
    transcript = (tmp_path / "run" / "transcript.json").read_text()
    assert "--network" in transcript and str(Path.home()) not in transcript.replace("\\\\", "\\")       # it has your name


def test_keys_and_the_home_folder_are_taken_out_of_every_text(monkeypatch):
    monkeypatch.setenv("SOME_API_KEY", KEY)
    monkeypatch.setattr(Path, "home", lambda: "C:\\Users\\Asha")
    dirty = f"key={KEY} " + json.dumps({"at": "C:\\Users\\Asha\\app"}) + " C:\\Users\\Asha\\x C:/Users/Asha/y"
    assert R.clean(dirty) == 'key=[key removed] {"at": "~\\\\app"} ~\\x ~/y'


def test_the_agent_is_locked_in(task, tmp_path, fake_grade):
    look = ("id -u; grep -E 'CapBnd|NoNewPrivs' /proc/self/status; cd /sys/fs/cgroup; cat memory.max cpu.max pids.max; "
            "python -c \"import socket; socket.create_connection(('1.1.1.1', 443), timeout=3)\"")
    find = "find / -name task.yaml -o -name 'test_core.py' -o -name report_card -o -name prompt.md 2>/dev/null; ls /work"
    model = FakeModel(look, find, READY)
    run_agent(task, model, tmp_path / "run")
    seen = [m["content"] for m in json.loads((tmp_path / "run" / "transcript.json").read_text())["messages"]]
    assert "1000\nCapBnd:\t0000000000000000\nNoNewPrivs:\t1\n1073741824\n100000 100000\n256\n" in seen[3]
    assert "Network is unreachable" in seen[3]
    assert "<output>\npolicy.md\nsolution.py\ntests\n</output>" in seen[5]               # and none of the files it must not see


def test_a_command_arrives_exactly_as_the_ai_wrote_it(task, tmp_path, fake_grade):
    text = "a \"b\" 'c' $HOME `id` \\n \\\\ %PATH% ^& é ₹\n  second line"
    run_agent(task, FakeModel(f"cat > solution.py <<'END'\n{text}\nEND", READY), tmp_path / "run")
    assert (tmp_path / "run" / "work" / "solution.py").read_bytes() == f"{text}\n".encode()


def test_an_infra_error_has_no_score_and_the_run_continues_later(task, tmp_path):
    first = FakeModel(f"{WHERE}; {SOLVE}", error=ConnectionError("daily limit reached"))
    result = run_agent(task, first, tmp_path / "run")
    assert (result["status"], result["score"], result["steps"]) == ("infra_error", None, 1)
    assert result["error"] == "ConnectionError: daily limit reached"
    assert json.loads((tmp_path / "run" / "result.json").read_text()) == result
    assert is_gone(container_in(first.told))
    second = FakeModel("cat solution.py", READY)
    result = run_agent(task, second, tmp_path / "run")
    assert (result["status"], result["score"], result["steps"]) == ("Submitted", 100, 3)   # one step before, two after
    assert "sed -i" in second.told and "return x * x" in second.told and "daily limit" not in second.told


def test_a_problem_while_grading_does_not_waste_the_attempt(task, tmp_path, monkeypatch):
    def broken(*words):
        raise RuntimeError("Docker problem")

    run_agent(task, FakeModel(error=ConnectionError("no network")), tmp_path / "run")
    with monkeypatch.context() as patched, pytest.raises(RuntimeError, match="Docker problem"):
        patched.setattr(R, "grade", broken)
        run_agent(task, FakeModel(SOLVE, READY), tmp_path / "run")
    asked_again = FakeModel(error=AssertionError("the model must not be asked again"))
    result = run_agent(task, asked_again, tmp_path / "run")
    assert (result["status"], result["steps"], result["score"]) == ("Submitted", 2, 100)


def test_other_settings_cannot_continue_an_attempt(task, tmp_path, monkeypatch, fake_grade):
    run_agent(task, FakeModel(error=ConnectionError("no network")), tmp_path / "run")
    monkeypatch.setattr(R, "STEPS", 61)
    with pytest.raises(ValueError, match="other settings"):
        run_agent(task, FakeModel(READY), tmp_path / "run")


def test_a_dead_container_is_an_infra_error(task, tmp_path, fake_grade):
    class Killer(FakeModel):
        """Somebody closes Docker while this model thinks about its second command."""

        def query(self, messages, **kwargs):
            if self.current_index == 0:
                subprocess.run(["docker", "kill", container_in(json.dumps(messages))], capture_output=True, check=True)
            return super().query(messages, **kwargs)

    result = run_agent(task, Killer(f"{WHERE}; {SOLVE}", "cat solution.py"), tmp_path / "run")
    assert (result["status"], result["steps"]) == ("infra_error", 1) and "the container stopped" in result["error"]
    model = FakeModel("cat solution.py", READY)
    assert run_agent(task, model, tmp_path / "run")["steps"] == 3 and "return x * x" in model.told
    roles = [m["role"] for m in json.loads((tmp_path / "run" / "transcript.json").read_text())["messages"]]
    assert roles == ["system", "user"] + ["assistant", "user"] * 2 + ["assistant", "exit"]       # the broken-off step is gone


def test_the_limits_stop_the_agent_and_its_work_is_graded(task, tmp_path, monkeypatch, fake_grade):
    monkeypatch.setattr(R, "STEPS", 2)
    monkeypatch.setattr(R, "COMMAND_SECONDS", 2)
    model = FakeModel("echo started; sleep 60", "pgrep sleep -a", "never asked")
    result = run_agent(task, model, tmp_path / "steps")
    assert (result["status"], result["steps"], result["score"]) == ("LimitsExceeded", 2, 50)
    seen = [m["content"] for m in json.loads((tmp_path / "steps" / "transcript.json").read_text())["messages"]]
    assert "<returncode>124</returncode>\n<output>\nstarted\n" in seen[3]                # stopped after 2 seconds
    assert "sleep 60" not in seen[5]                                                     # and really gone
    monkeypatch.setattr(R, "MINUTES", 1 / 60)
    result = run_agent(task, FakeModel("sleep 1.5", "never asked"), tmp_path / "time")
    assert (result["status"], result["steps"], result["score"]) == ("TimeExceeded", 1, 50)


def test_a_link_never_brings_a_private_file_into_the_patch(tmp_path):
    (tmp_path / "private.txt").write_text("a private text")
    for name in ("repo", "work"):
        (tmp_path / name / "src").mkdir(parents=True)
    (tmp_path / "work" / "src" / "new.py").write_text("x = 1\n")
    try:
        (tmp_path / "work" / "src" / "link.py").symlink_to(tmp_path / "private.txt")
        (tmp_path / "work" / "src" / "folder").symlink_to(tmp_path, target_is_directory=True)
    except OSError:
        pytest.skip("this computer does not allow links")
    R.take_patch(tmp_path / "repo", tmp_path / "work", ["src"], tmp_path / "patch.diff")
    patch = (tmp_path / "patch.diff").read_text()
    assert "x = 1" in patch and patch.count("diff --git") == 1


def test_a_model_that_is_too_new_for_the_library_needs_its_size(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    with pytest.raises(ValueError, match="--context"):
        R.make_model("gemini/a-model-of-tomorrow")
    assert R.make_model("gemini/a-model-of-tomorrow", context=200_000).context_window == 200_000


def test_a_real_rate_limit_is_an_infra_error(task, tmp_path, monkeypatch):
    monkeypatch.setenv("MSWEA_MODEL_RETRY_STOP_AFTER_ATTEMPT", "1")
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):             # a missing key is noticed before anything starts
        R.make_model("gemini/gemini-flash-latest")
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    model = R.make_model("gemini/gemini-flash-latest")
    assert model.config.model_kwargs["timeout"] == 300
    model.config.model_kwargs["mock_response"] = "litellm.RateLimitError"                # litellm raises it without asking Google
    result = run_agent(task, model, tmp_path / "run")
    assert (result["status"], result["score"], result["steps"]) == ("infra_error", None, 0)
    assert result["error"].startswith("RateLimitError")


def test_the_command_line(task, tmp_path, monkeypatch, capsys):
    words = ["run-agent", "--task", str(task), "--model", "gemini/some-model", "--out", str(tmp_path / "run")]
    monkeypatch.setattr(R, "make_model", lambda name, context: FakeModel(error=ConnectionError("no network")))
    assert cli.main(words) == 1
    assert "infra_error" in capsys.readouterr().out
    monkeypatch.setattr(R, "make_model", lambda name, context: FakeModel(SOLVE, READY))
    assert cli.main(words) == 0
    out = capsys.readouterr().out
    assert "Submitted after 2 steps" in out and "Score: 100 / 100" in out
