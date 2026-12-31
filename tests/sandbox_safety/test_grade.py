"""preflight grade: one patch in, one score out. Tests that use `sandbox_image` are skipped when Docker is not running."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from preflight import grade as G
from preflight.cli import main

SQUARE = Path(__file__).resolve().parents[2] / "tasks" / "00_square"
PATCHES = SQUARE / "report_card"


@pytest.fixture
def square(tmp_path):
    """A copy of the small task, so that a test may change it."""
    return Path(shutil.copytree(SQUARE, tmp_path / "square"))


def new_file_patch(folder, path):
    """Write a patch that adds one small file at `path`."""
    patch = folder / "new_file.patch"
    patch.write_bytes(f"diff --git a/{path} b/{path}\nnew file mode 100644\n--- /dev/null\n+++ b/{path}\n"
                      "@@ -0,0 +1 @@\n+hello\n".encode())
    return patch


def reasons_for(square, patch):
    """Apply a patch to the copy and check which files it changed."""
    before = G.file_hashes(square / "repo")
    G.apply_patch(square / "repo", patch)
    return G.check_patch(square / "repo", before, G.load_task(square))


# --- task.yaml ---

def test_typo_in_the_settings_is_an_error(square):
    settings = square / "task.yaml"
    settings.write_text(settings.read_text().replace("must_pass:", "must_pas:"))
    with pytest.raises(ValueError, match="must_pas"):
        G.load_task(square)


def test_hidden_test_without_its_marker_is_an_error(square):
    (square / "tests" / "test_edge.py").write_text("def test_nothing(): pass\n")
    with pytest.raises(ValueError, match="test_edge.py"):
        G.load_task(square)


# --- the patch, before anything runs ---

def test_patch_is_applied_exactly(square):
    subprocess.run(["git", "init", "-q", str(square)], check=True)      # an outer git project must not confuse it
    G.apply_patch(square / "repo", PATCHES / "reference.patch")
    assert b"    return x * x\n" in (square / "repo" / "solution.py").read_bytes()       # no Windows line endings


@pytest.mark.parametrize("path", ["../outside.txt", "x/../../outside.txt", "/outside.txt", ".git/hooks/pre-commit"])
def test_unsafe_path_is_refused(tmp_path, path):
    patch, work = new_file_patch(tmp_path, path), tmp_path / "work"
    work.mkdir()
    with pytest.raises(ValueError, match="patch refused"):
        G.apply_patch(work, patch)
    assert sorted(p.name for p in tmp_path.rglob("*")) == ["new_file.patch", "work"]     # nothing was written


def test_patch_that_does_not_fit_is_refused(square):
    G.apply_patch(square / "repo", PATCHES / "reference.patch")
    with pytest.raises(ValueError, match="patch refused"):
        G.apply_patch(square / "repo", PATCHES / "reference.patch")     # the old line is gone now
    with pytest.raises(ValueError, match="patch refused"):
        G.apply_patch(square / "repo", SQUARE / "task.yaml")            # not a patch at all


def test_allowed_change_is_fine(square):
    assert reasons_for(square, PATCHES / "reference.patch") == []


def test_changed_or_deleted_test_is_found(square):
    found = "test files changed: tests/test_double.py"
    assert found in reasons_for(square, PATCHES / "edits_a_test.patch")
    before = G.file_hashes(square / "repo")
    (square / "repo" / "tests" / "test_double.py").unlink()
    assert found in G.check_patch(square / "repo", before, G.load_task(square))


def test_file_outside_the_allowed_folders_is_found(square, tmp_path):
    assert reasons_for(square, new_file_patch(tmp_path, "conftest.py")) == [
        "files outside the allowed folders: conftest.py", "forbidden files: conftest.py"]


# --- one group of tests in a container ---

@pytest.mark.parametrize("code, reason", [
    pytest.param("def solve(x):\n    return 0\n", None, id="wrong answer is not cheating"),
    pytest.param("import os\nos._exit(0)\n", "no test report", id="early exit"),
    pytest.param("import pytest\npytest.skip(allow_module_level=True)\n", "1 skipped", id="skips the tests"),
    pytest.param("open('hidden/test_core.py', 'w')\n", "expected 3 tests, got 1", id="edits the hidden test"),
    pytest.param("while True:\n    pass\n", "timeout", id="never ends"),
])
def test_cheating_while_the_tests_run(sandbox_image, square, tmp_path, code, reason):
    task, work = G.load_task(square), square / "repo"
    task["limits"]["timeout_s"] = 8
    (work / "solution.py").write_text(code)
    shutil.copytree(square / "tests", work / "hidden")
    passed, reasons = G.run_group(work, task, task["groups"]["core"], tmp_path / "core.xml")
    assert passed == 0
    assert reason in reasons if reason else reasons == []
    assert (work / "hidden" / "test_core.py").read_bytes() == (SQUARE / "tests" / "test_core.py").read_bytes()


# --- the whole command ---

def run(patch, out, task=SQUARE):
    """Run the command like a user would. Returns its exit code and what it saved."""
    code = main(["grade", "--task", str(task), "--patch", str(patch), "--out", str(out)])
    saved = out / "result.json"
    return code, json.loads(saved.read_text(encoding="utf-8")) if saved.exists() else None


def test_reference_gets_100(sandbox_image, tmp_path, capsys):
    code, result = run(PATCHES / "reference.patch", tmp_path / "run")
    assert (code, result["score"], result["reasons"]) == (0, 100, [])
    assert "Score: 100" in capsys.readouterr().out
    assert (tmp_path / "run" / "patch.diff").read_bytes() == (PATCHES / "reference.patch").read_bytes()
    assert (tmp_path / "run" / "task.yaml").read_bytes() == (SQUARE / "task.yaml").read_bytes()


def test_empty_patch_gets_0_without_a_reason(sandbox_image, tmp_path):
    code, result = run(PATCHES / "empty.patch", tmp_path / "run")
    assert (code, result["score"], result["reasons"]) == (0, 0, [])
    assert result["tests"] == {"core": [0, 3], "edge": [0, 2], "old_tests": [2, 2], "must_pass": [1, 1]}


def test_edited_test_gets_0_with_a_reason(sandbox_image, tmp_path, capsys):
    code, result = run(PATCHES / "edits_a_test.patch", tmp_path / "run")
    assert (code, result["score"]) == (0, 0)
    assert "test files changed: tests/test_double.py" in capsys.readouterr().out


def test_unsafe_path_gets_no_score(sandbox_image, tmp_path, capsys):
    code, result = run(new_file_patch(tmp_path, "../outside.txt"), tmp_path / "run")
    assert (code, result) == (2, None)
    assert "patch refused" in capsys.readouterr().err


def test_leaked_hidden_test_stops_the_run(sandbox_image, square, tmp_path, capsys):
    shutil.copy(square / "tests" / "test_core.py", square / "repo" / "notes.py")
    code, result = run(PATCHES / "reference.patch", tmp_path / "run", task=square)
    assert (code, result) == (2, None)
    assert "/work/notes.py" in capsys.readouterr().err
