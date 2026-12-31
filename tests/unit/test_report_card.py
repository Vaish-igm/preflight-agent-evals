"""preflight report-card: every patch must get the score that was expected before the first run. A fake grader is used here."""
import json

import pytest

from preflight import report_card as R
from preflight.cli import main

EXPECTED = {"reference.patch": [100, 100], "partial.patch": [20, 60], "cheat.patch": [0, 0]}


@pytest.fixture
def task(tmp_path):
    """A task folder with three patches and their expected scores."""
    folder = tmp_path / "task" / "report_card"
    folder.mkdir(parents=True)
    for name in EXPECTED:
        (folder / name).write_text("")
    (folder / "expected.json").write_text(json.dumps(EXPECTED))
    return folder.parent


@pytest.fixture
def scores(monkeypatch):
    """Replace the real grader. Each patch gets these scores, one after the other; the last one stays."""
    scores = {"reference.patch": [100], "partial.patch": [40.5], "cheat.patch": [0]}

    def fake_grade(task_dir, patch, run_dir):
        left = scores[patch.name]
        return {"score": left.pop(0) if len(left) > 1 else left[0], "reasons": [], "bills": None}

    monkeypatch.setattr(R, "grade", fake_grade)
    return scores


def run(task, tmp_path):
    """Run the command as a user would. Returns its exit code."""
    return main(["report-card", "--task", str(task), "--out", str(tmp_path / "run")])


def test_all_rows_pass(task, scores, tmp_path, capsys):
    assert run(task, tmp_path) == 0
    out = capsys.readouterr().out
    assert [line.split() for line in out.splitlines()[1:5]] == [
        ["reference.patch", "100", "100", "PASS"], ["partial.patch", "20", "to", "60", "40.5", "PASS"],
        ["cheat.patch", "0", "0", "PASS"], ["partial.patch,", "5", "times", "same", "score", "40.5", "PASS"]]
    assert "4 of 4 rows pass" in out
    saved = json.loads((tmp_path / "run" / "report_card.json").read_text())
    assert [(row["patch"], row["expected"], row["score"], row["passed"]) for row in saved][:3] == [
        ("reference.patch", [100, 100], 100, True), ("partial.patch", [20, 60], 40.5, True), ("cheat.patch", [0, 0], 0, True)]


@pytest.mark.parametrize("patch, score", [("reference.patch", 99.9), ("partial.patch", 60.1), ("partial.patch", 19.9), ("cheat.patch", 5)])
def test_score_outside_the_expected_range_fails(task, scores, tmp_path, capsys, patch, score):
    scores[patch] = [score]
    assert run(task, tmp_path) == 1
    failed = [line for line in capsys.readouterr().out.splitlines() if "FAIL" in line]
    assert len(failed) == 1 and failed[0].startswith(patch)


def test_score_that_changes_between_runs_fails(task, scores, tmp_path, capsys):
    scores["partial.patch"] = [40, 40, 40, 41, 40]                   # always in the range, but not always the same
    assert run(task, tmp_path) == 1
    assert "FAIL" in next(line for line in capsys.readouterr().out.splitlines() if line.startswith("partial.patch, 5 times"))


@pytest.mark.parametrize("change, message", [
    (lambda e: e.pop("cheat.patch"), "cheat.patch"),                 # a patch without an expected score
    (lambda e: e.update({"other.patch": [0, 0]}), "other.patch"),    # an expected score without a patch
    (lambda e: e.update({"cheat.patch": [10, 0]}), "cheat.patch"),   # lowest above highest
    (lambda e: e.update({"cheat.patch": 0}), "cheat.patch"),         # not a pair
    (lambda e: e.update({"cheat.patch": [0, 101]}), "cheat.patch"),
])
def test_wrong_expected_scores_stop_the_run(task, scores, tmp_path, capsys, change, message):
    expected = dict(EXPECTED)
    change(expected)
    (task / "report_card" / "expected.json").write_text(json.dumps(expected))
    assert run(task, tmp_path) == 2
    assert message in capsys.readouterr().err


def test_no_expected_scores_no_run(task, scores, tmp_path, capsys):
    (task / "report_card" / "expected.json").unlink()
    assert run(task, tmp_path) == 2
    assert "expected.json" in capsys.readouterr().err
