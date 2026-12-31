"""scripts/make_results.py: the numbers and the chart in docs/ come from the saved runs."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import make_results as m  # noqa: E402


def attempt(name, score, wrong=0, visible=3, damaged=0, label="gave up", status="Submitted"):
    """One attempt as read_attempts() gives it. With wrong=None the app did not start."""
    bills = None if wrong is None else {"total": 24, "wrong": wrong, "right_before": 11, "damaged": damaged}
    return {"name": name, "agent": name.rsplit("_", 1)[0], "score": score, "status": status, "steps": 60, "label": label,
            "tests": {"visible": [visible, 3], "rules": [15, 19]}, "bills": bills}


def test_the_page_and_the_chart_in_docs_are_up_to_date():
    """If this fails, run scripts/make_results.py. It fails too when somebody changes a number by hand."""
    page, svg = m.build(ROOT)
    assert page == (ROOT / "docs/RESULTS.md").read_text(encoding="utf-8")
    assert svg == (ROOT / "docs/attempts.svg").read_text(encoding="utf-8")


def test_the_readme_has_the_same_numbers():
    """The headline and the table in the README are the ones of docs/RESULTS.md."""
    readme, attempts = (ROOT / "README.md").read_text(encoding="utf-8"), m.read_attempts(ROOT)
    assert m.headline(attempts) in readme and m.agent_table(attempts) in readme


def test_the_saved_patches_keep_their_line_endings():
    """On Windows git changes line endings on checkout, and then a patch does not fit any more. .gitattributes stops that."""
    patches = list((ROOT / m.RUNS).glob("*/patch.diff"))
    assert len(patches) == 6 and not any(b"\r" in patch.read_bytes() for patch in patches)


def test_main_writes_both_files(tmp_path, monkeypatch):
    for folder in ("scripts", "docs"):
        (tmp_path / folder).mkdir()
    (tmp_path / "docs/RESULTS.md").write_text(f"above\n{m.START}\nold\n{m.END}\nbelow\n", encoding="utf-8")
    write_runs(tmp_path, {"a_1": 50}, ["a_1"])
    monkeypatch.setattr(m, "__file__", str(tmp_path / "scripts/make_results.py"))
    m.main()
    page = (tmp_path / "docs/RESULTS.md").read_text(encoding="utf-8")
    assert page.startswith("above\n") and page.endswith("\nbelow\n") and "50.00" in page and "old" not in page
    assert (tmp_path / "docs/attempts.svg").read_text(encoding="utf-8").startswith("<svg")


def write_runs(root, scores, labelled):
    """A results folder with one attempt for each score, and a failures.csv with these labels."""
    for name, score in scores.items():
        folder = root / m.RUNS / name
        folder.mkdir(parents=True)
        (folder / "result.json").write_text(json.dumps(attempt(name, score)), encoding="utf-8")
    lines = ["attempt,label,evidence"] + [f'{name},out of time,"one, line"' for name in labelled]
    (root / "failures.csv").write_text("\n".join(lines), encoding="utf-8")


def test_every_attempt_gets_its_label(tmp_path):
    write_runs(tmp_path, {"b_1": 7, "a_2": 5}, ["b_1", "a_2"])
    assert [(a["name"], a["agent"], a["label"], a["score"]) for a in m.read_attempts(tmp_path)] == [
        ("a_2", "a", "out of time", 5), ("b_1", "b", "out of time", 7)]


@pytest.mark.parametrize("labelled", [["a_1"], ["a_1", "a_2", "a_3"]])
def test_a_missing_or_an_extra_label_is_an_error(tmp_path, labelled):
    write_runs(tmp_path, {"a_1": 5, "a_2": 5}, labelled)
    with pytest.raises(ValueError, match="same attempts"):
        m.read_attempts(tmp_path)


def test_the_headline_counts_only_attempts_that_passed_every_visible_test():
    attempts = [attempt("a_1", 80, wrong=2), attempt("a_2", 96), attempt("a_3", 40, wrong=9, visible=2), attempt("a_4", 0, wrong=None, visible=0)]
    assert m.green(attempts) == attempts[:2]
    assert m.headline(attempts) == ("**2 of 48 bills (4.17%) are wrong in the attempts that passed every visible test.** "
                                    "There are 2 such attempts, and 1 of them have wrong bills.")
    assert "No attempt passed every visible test" in m.headline(attempts[2:])


def test_a_share_leaves_out_apps_that_did_not_start():
    dead = attempt("a_1", 0, wrong=None)
    assert m.share([dead, attempt("a_2", 80, wrong=3)], "wrong", "total") == "3 of 24 (12.5%)"
    assert m.share([attempt("a_2", 80)], "damaged", "right_before") == "0 of 11 (0%)"
    assert m.share([dead], "wrong", "total") == "no bill could be checked"


def test_the_agent_table_has_the_mean_of_every_attempt():
    rows = m.agent_table([attempt("b_1", 90, damaged=4), attempt("a_1", 100), attempt("a_2", 0, wrong=None, visible=0)]).splitlines()[2:]
    assert rows == [f"| a | 2 | 50.00 | 1 of 2 | 0 of 24 (0%) | 0 of 11 (0%) | `{m.RUNS}/a_*` |",
                    f"| b | 1 | 90.00 | 1 of 1 | 0 of 24 (0%) | 4 of 11 (36.4%) | `{m.RUNS}/b_*` |"]


def test_the_attempt_table_links_to_the_folder():
    rows = m.attempt_table([attempt("a_1", 81.21, wrong=2), attempt("a_2", 0, wrong=None, visible=0, status="LimitsExceeded")]).splitlines()[2:]
    assert rows == [f"| [a_1](../{m.RUNS}/a_1) | 81.21 | 3 of 3 | 15 of 19 | 2 of 24 | handed in, 60 steps | gave up |",
                    f"| [a_2](../{m.RUNS}/a_2) | 0 | 0 of 3 | 15 of 19 | app did not start | stopped by the limit, 60 steps | gave up |"]


def test_labels_are_counted():
    attempts = [attempt("a_1", 1, label="x"), attempt("a_2", 1, label="z"), attempt("a_3", 1, label="z"), attempt("a_4", 1, label="b")]
    assert m.label_table(attempts).splitlines()[2:] == ["| z | 2 |", "| b | 1 |", "| x | 1 |"]


def test_the_chart_has_one_dot_for_each_attempt_at_its_score():
    attempts = [attempt("a_1", 50, wrong=2), attempt("a_2", 50, wrong=2), attempt("b_1", 0, wrong=None, visible=0)]
    svg = m.chart(attempts)
    dots = re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', svg)[2:]          # the first two are the legend
    assert len(set(dots)) == len(attempts)                                                    # equal scores do not hide each other
    assert [x for x, _, _ in dots] == ["445", "445", "180"]                                   # 50 is in the middle of the axis, 0 at its start
    assert [r for _, _, r in dots] == ["7", "7", "5.5"]                                       # full: passed every visible test
    assert ">2 wrong<" in svg and ">app did not start<" in svg


def test_only_the_part_between_the_marks_changes():
    page = f"one\n{m.START}\nold\n{m.END}\ntwo\n"
    assert m.fill(page, "new") == f"one\n{m.START}\n\nnew\n\n{m.END}\ntwo\n"
