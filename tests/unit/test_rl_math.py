import numpy as np
from preflight.train.rl_math import grpo_advantages, ppo_clipped_objective, kl_divergence, kl_grpo_estimator


def test_grpo():
    assert np.allclose(grpo_advantages([1, 0, 0, 1]), [1, -1, -1, 1], atol=1e-4)
    assert np.allclose(grpo_advantages([1, 1, 1, 1]), [0, 0, 0, 0])


def test_ppo_clip():
    assert np.isclose(ppo_clipped_objective(1.5, 1.0), 1.2)
    assert np.isclose(ppo_clipped_objective(0.9, 1.0), 0.9)
    assert np.isclose(ppo_clipped_objective(0.5, -1.0), -0.8)   # A < 0: clip at 0.8


def test_kl():
    assert np.isclose(kl_divergence([0.5, 0.5], [0.5, 0.5]), 0.0)
    assert np.isclose(kl_divergence([0.5, 0.5], [0.25, 0.75]), 0.1438, atol=1e-3)
    assert np.isclose(kl_grpo_estimator(np.log(0.5), np.log(0.5)), 0.0)
    assert np.isclose(kl_grpo_estimator(np.log(0.5), np.log(0.25)), 0.1931, atol=1e-3)


def test_ppo_clip_array():
    out = ppo_clipped_objective(np.array([1.5, 0.9, 0.5]), np.array([1.0, 1.0, -1.0]))
    assert np.allclose(out, [1.2, 0.9, -0.8])


def test_kl_zero_prob():
    assert np.isclose(kl_divergence([1.0, 0.0], [0.5, 0.5]), np.log(2))   # 0·log0 = 0
