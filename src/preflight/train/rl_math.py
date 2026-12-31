"""RL maths: GRPO advantages, PPO clip, KL."""
import numpy as np


def grpo_advantages(rewards, eps=1e-8):
    """The rewards of G answers to one prompt -> the advantage of every answer."""
    r = np.array(rewards, dtype=float)   # list -> numpy array
    mean = np.mean(r)                    # group average = baseline
    std = np.std(r)                      # population std
    return (r - mean) / (std + eps)      # eps: no division by zero when std = 0


def ppo_clipped_objective(ratio, advantage, clip_eps=0.2):
    """ratio = new policy / old policy. Works with a number and with an array."""
    ratio = np.asarray(ratio, dtype=float)
    advantage = np.asarray(advantage, dtype=float)
    unclipped = ratio * advantage
    clipped = np.clip(ratio, 1 - clip_eps, 1 + clip_eps) * advantage
    return np.minimum(unclipped, clipped)  # pessimistic = safe update


def kl_divergence(p, q):
    """KL(p || q) between two probability lists."""
    p = np.array(p, dtype=float)
    q = np.array(q, dtype=float)
    if p.shape != q.shape:
        raise ValueError("p and q must have the same length")
    mask = p > 0                         # terms with p = 0 add 0
    return float(np.sum(p[mask] * np.log(p[mask] / q[mask])))


def kl_grpo_estimator(logp, logp_ref):
    """The per-token KL estimate of GRPO (DeepSeekMath); always >= 0."""
    ratio = np.exp(logp_ref - logp)
    return float(ratio - np.log(ratio) - 1)
