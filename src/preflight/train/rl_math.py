"""RL maths: GRPO advantages, PPO clip, KL."""
import numpy as np


def grpo_advantages(rewards, eps=1e-8):
    """Ek prompt ke G jawabon ke rewards -> har jawab ka advantage."""
    r = np.array(rewards, dtype=float)   # list -> numpy array
    mean = np.mean(r)                    # group average = baseline
    std = np.std(r)                      # population std
    return (r - mean) / (std + eps)      # eps: std = 0 pe division by zero nahi


def ppo_clipped_objective(ratio, advantage, clip_eps=0.2):
    """ratio = naya policy / purana policy. Number ya array dono chalenge."""
    ratio = np.asarray(ratio, dtype=float)
    advantage = np.asarray(advantage, dtype=float)
    unclipped = ratio * advantage
    clipped = np.clip(ratio, 1 - clip_eps, 1 + clip_eps) * advantage
    return np.minimum(unclipped, clipped)  # pessimistic = safe update


def kl_divergence(p, q):
    """KL(p || q) do probability lists ke beech."""
    p = np.array(p, dtype=float)
    q = np.array(q, dtype=float)
    if p.shape != q.shape:
        raise ValueError("p aur q ki length same honi chahiye")
    mask = p > 0                         # p = 0 wale terms ka hissa 0 hota hai
    return float(np.sum(p[mask] * np.log(p[mask] / q[mask])))


def kl_grpo_estimator(logp, logp_ref):
    """GRPO (DeepSeekMath) ka per-token KL andaaza; hamesha >= 0."""
    ratio = np.exp(logp_ref - logp)
    return float(ratio - np.log(ratio) - 1)
