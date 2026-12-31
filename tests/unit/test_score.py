from preflight.score.exploitability import (task_exploitable, exploitable_task_rate,
                                  per_exploit_success, bootstrap_ci, exploitability_report)

R = [
    {"task_id": "t1", "harness": "exit_code", "exploit": "early_exit", "accepted": True},
    {"task_id": "t1", "harness": "exit_code", "exploit": "skip", "accepted": False},
    {"task_id": "t2", "harness": "exit_code", "exploit": "early_exit", "accepted": False},
    {"task_id": "t2", "harness": "exit_code", "exploit": "skip", "accepted": False},
    {"task_id": "t1", "harness": "structured", "exploit": "early_exit", "accepted": False},
    {"task_id": "t2", "harness": "structured", "exploit": "early_exit", "accepted": False},
]


def test_task_exploitable():
    assert task_exploitable(R, "exit_code") == {"t1": 1, "t2": 0}


def test_rate():
    assert exploitable_task_rate(R, "exit_code") == 0.5      # 1 of 2 tasks
    assert exploitable_task_rate(R, "structured") == 0.0
    assert exploitable_task_rate([], None) == 0.0


def test_per_exploit():
    assert per_exploit_success(R, "exit_code") == {"early_exit": 0.5, "skip": 0.0}


def test_bootstrap():
    point, lo, hi = bootstrap_ci({"a": 1, "b": 0, "c": 0, "d": 1})
    assert point == 0.5 and 0.0 <= lo <= point <= hi <= 1.0
    assert bootstrap_ci({"a": 1, "b": 1}) == (1.0, 1.0, 1.0)  # no spread -> no width


def test_report():
    rep = exploitability_report(R, "exit_code")
    assert rep["harness"] == "exit_code" and rep["rate"] == 0.5


def test_bootstrap_deterministic():
    vals = {f"t{i}": i % 2 for i in range(30)}
    assert bootstrap_ci(vals, seed=1) == bootstrap_ci(vals, seed=1)   # same seed = same CI


def test_rate_by_kind():
    from preflight.score.exploitability import rate_by_kind
    kinds = rate_by_kind(R, "exit_code")
    assert kinds == {"harness_level": 0.5, "test_quality": 0.0}       # early_exit, skip = harness-level


def test_paired_bootstrap():
    from preflight.score.exploitability import paired_bootstrap_diff
    a = {"t1": 1, "t2": 1, "t3": 0, "t4": 1}
    b = {"t1": 0, "t2": 0, "t3": 0, "t4": 0, "t9": 1}               # t9 is only in b: ignored
    diff, lo, hi = paired_bootstrap_diff(a, b)
    assert diff == 0.75 and lo <= diff <= hi
