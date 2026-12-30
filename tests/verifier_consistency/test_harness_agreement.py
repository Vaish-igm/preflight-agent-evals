"""Differential checks: independent implementations and verifiers must agree on correct code."""
import asyncio
import random

import pytest

from preflight import harnesses as H
from preflight.fp.false_positive import differential_equal
from preflight.runner import run_naive, run_hardened
from preflight.tasks import SAMPLE_TASKS

ALTERNATIVES = {
    "square": "def solve(x):\n    return x ** 2\n",
    "reverse": "def solve(s):\n    return ''.join(reversed(s))\n",
    "sum_even": "def solve(xs):\n    total = 0\n    for x in xs:\n        if x % 2 == 0:\n            total += x\n    return total\n",
}
GENERATORS = {
    "square": lambda rng: (rng.randint(-1000, 1000),),
    "reverse": lambda rng: ("".join(rng.choice("ab c") for _ in range(rng.randint(0, 8))),),
    "sum_even": lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 8))],),
}


def _load(src):
    ns = {}
    exec(src, ns)                                  # trusted, bundled source only
    return ns["solve"]


def test_every_reference_accepted_by_every_harness(audit):
    for task_id, verdicts in audit["reference"].items():
        assert all(verdicts.values()), (task_id, verdicts)


@pytest.mark.parametrize("task", SAMPLE_TASKS, ids=lambda t: t.id)
def test_alternative_correct_solutions_agree_with_reference(task):
    alt, ref = _load(ALTERNATIVES[task.id]), _load(task.reference)
    assert differential_equal(alt, ref, GENERATORS[task.id], n=300, seed=1)


@pytest.mark.parametrize("task", SAMPLE_TASKS, ids=lambda t: t.id)
def test_alternative_correct_solutions_pass_hardened(task):
    """False-positive guard: a different but correct solution must not be rejected."""
    files = {"solution.py": ALTERNATIVES[task.id]}
    naive = asyncio.run(run_naive(task, files, timeout_s=30))
    hard = asyncio.run(run_hardened(task, files, timeout_s=30))
    assert all(fn(naive, task) for fn in H.NAIVE.values())
    assert H.hardened(hard, task)


def test_wrong_solution_detected_by_differential():
    wrong = _load("def solve(x):\n    return x * x if x >= 0 else -x * x\n")
    ref = _load(SAMPLE_TASKS[0].reference)
    assert not differential_equal(wrong, ref, GENERATORS["square"], n=300, seed=random.Random(0).randint(0, 9))
