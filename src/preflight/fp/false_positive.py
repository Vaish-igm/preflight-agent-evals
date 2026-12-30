"""False positives: hardened checker sahi solution ko fail to nahi kar raha?"""
import random


def _run(fn, x):
    # Output ya exception ka type; dono compare ho sakte hain
    try:
        return ("ok", fn(*x))
    except Exception as e:          # noqa: BLE001
        return ("error", type(e).__name__)


def differential_equal(candidate, reference, input_gen, n=200, seed=0, equal=None):
    """Candidate aur reference ko n random inputs pe chalao; har output same?
    input_gen(rng) -> args ka tuple.
    equal(a, b) -> bool: custom comparison (jaise floats ke liye math.isclose).
    None = normal ==."""
    rng = random.Random(seed)       # seed = har baar same inputs (reproducible)
    for _ in range(n):
        x = input_gen(rng)
        got, want = _run(candidate, x), _run(reference, x)
        if got[0] != want[0]:       # ek ne error diya, doosre ne nahi
            return False
        same = equal(got[1], want[1]) if (equal and got[0] == "ok") else got == want
        if not same:
            return False            # ek bhi farak = candidate "sahi" nahi maana
    return True


def false_positive_rate(verdicts):
    """verdicts: sahi (verified) alternative solutions pe hardened checker ke
    pass/fail (True = pass). FP rate = fail hue / total."""
    if not verdicts:
        return 0.0
    rejected = sum(1 for v in verdicts if not v)
    return rejected / len(verdicts)
