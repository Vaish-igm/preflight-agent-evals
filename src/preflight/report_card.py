"""Tests the grader of one task: every patch in report_card/ must get the score that was expected before the first run.

expected.json has the lowest and the highest score that is fine for each patch, for example {"empty.patch": [0, 0]}.
"""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from preflight.grade import grade

TIMES = 5                                              # one patch is graded this often: its score must not change
SIDE_BY_SIDE = 4                                       # more would only slow each other down on a laptop


def load_expected(folder):
    """Read expected.json. It must have a pair [lowest, highest] for every patch in the folder, and nothing else."""
    file = Path(folder) / "expected.json"
    if not file.exists():
        raise ValueError(f"{file} is missing: the expected scores come before the first run")
    try:
        expected = json.loads(file.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        raise ValueError(f"expected.json, line {e.lineno}: {e.msg}") from None
    patches = {path.name for path in Path(folder).glob("*.patch")}
    if set(expected) != patches:
        raise ValueError(f"expected.json does not match the patches: {', '.join(sorted(set(expected) ^ patches))}")
    for name, pair in expected.items():
        if not (isinstance(pair, list) and len(pair) == 2 and 0 <= pair[0] <= pair[1] <= 100):
            raise ValueError(f"expected.json, {name}: write the lowest and the highest score, for example [0, 10]")
    return expected


def report_card(task_dir, run_dir):
    """Grade every patch once, and one of them 5 times. Saves the rows of the table in report_card.json and returns them.

    The patch that is graded again is the first one with a score in between, because that score can change most easily.
    """
    folder, run_dir = Path(task_dir) / "report_card", Path(run_dir)
    expected = load_expected(folder)
    again = next((name for name, (low, high) in expected.items() if low < 100 and high > 0), "reference.patch")
    jobs = [(name, 1) for name in expected] + [(again, time) for time in range(2, TIMES + 1)]
    with ThreadPoolExecutor(SIDE_BY_SIDE) as pool:
        results = dict(zip(jobs, pool.map(
            lambda job: grade(task_dir, folder / job[0], run_dir / f"{Path(job[0]).stem}_{job[1]}"), jobs)))
    rows = []
    for name, (low, high) in expected.items():
        result = results[name, 1]
        rows.append({"patch": name, "expected": [low, high], "score": result["score"],
                     "passed": low <= result["score"] <= high, "reasons": result["reasons"]})
    scores = [result["score"] for (name, _), result in results.items() if name == again]
    rows.append({"patch": f"{again}, {TIMES} times", "expected": "same score", "score": scores,
                 "passed": len(set(scores)) == 1, "reasons": []})
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "report_card.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    return rows
