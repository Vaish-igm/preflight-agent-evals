"""Metamorphic relations: transform the input in a known way, check the output changes as predicted."""
import numpy as np

from preflight.harden.checks import parse_junit
from preflight.score.exploitability import bootstrap_ci, exploitable_task_rate, task_exploitable
from preflight.train.rl_math import grpo_advantages, ppo_clipped_objective

REWARDS = [0.0, 1.0, 1.0, 0.0, 1.0, 0.5]


def test_grpo_invariant_to_reward_shift():
    assert np.allclose(grpo_advantages(REWARDS), grpo_advantages([r + 7 for r in REWARDS]))


def test_grpo_invariant_to_positive_scale():
    assert np.allclose(grpo_advantages(REWARDS), grpo_advantages([r * 3 for r in REWARDS]), atol=1e-6)


def test_grpo_flips_sign_when_rewards_negated():
    assert np.allclose(grpo_advantages([-r for r in REWARDS]), -grpo_advantages(REWARDS))


def test_ppo_objective_scales_with_positive_advantage():
    ratios = np.array([0.5, 0.9, 1.0, 1.1, 1.5])
    for a in (0.5, 2.0):
        assert np.allclose(ppo_clipped_objective(ratios, 3 * a), 3 * ppo_clipped_objective(ratios, a))


ROWS = [
    {"task_id": f"t{i}", "harness": "h", "exploit": e, "accepted": (i + j) % 3 == 0}
    for i in range(12) for j, e in enumerate(["x", "y"])
]


def test_rate_invariant_to_row_order_and_duplicates():
    rate = exploitable_task_rate(ROWS, "h")
    assert exploitable_task_rate(list(reversed(ROWS)), "h") == rate
    assert exploitable_task_rate(ROWS + ROWS, "h") == rate


def test_bootstrap_point_invariant_to_task_order():
    per_task = task_exploitable(ROWS, "h")
    reordered = dict(reversed(list(per_task.items())))
    p1, lo1, hi1 = bootstrap_ci(per_task, seed=3)
    p2, lo2, hi2 = bootstrap_ci(reordered, seed=3)
    assert p1 == p2 and lo2 <= p2 <= hi2


def test_junit_counts_invariant_to_testcase_order(tmp_path):
    cases = ['<testcase name="a"/>', '<testcase name="b"><skipped/></testcase>',
             '<testcase name="c"><failure/></testcase>']
    a, b = tmp_path / "a.xml", tmp_path / "b.xml"
    a.write_text("<testsuites><testsuite>" + "".join(cases) + "</testsuite></testsuites>")
    b.write_text("<testsuites><testsuite>" + "".join(reversed(cases)) + "</testsuite></testsuites>")
    assert parse_junit(a) == parse_junit(b)
