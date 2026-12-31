"""False positives: does the hardened checker fail a correct solution?"""
import random


def _run(fn, x):
    # The output, or the type of the exception; both can be compared
    try:
        return ("ok", fn(*x))
    except Exception as e:          # noqa: BLE001
        return ("error", type(e).__name__)


def differential_equal(candidate, reference, input_gen, n=200, seed=0, equal=None):
    """Run candidate and reference on n random inputs. Is every output the same?
    input_gen(rng) -> a tuple of arguments.
    equal(a, b) -> bool: a custom comparison (for example math.isclose for floats).
    None = the normal ==."""
    rng = random.Random(seed)       # seed = the same inputs every time (reproducible)
    for _ in range(n):
        x = input_gen(rng)
        got, want = _run(candidate, x), _run(reference, x)
        if got[0] != want[0]:       # one gave an error, the other did not
            return False
        same = equal(got[1], want[1]) if (equal and got[0] == "ok") else got == want
        if not same:
            return False            # one difference = the candidate does not count as "correct"
    return True


def false_positive_rate(verdicts):
    """verdicts: what the hardened checker said about correct (verified) alternative
    solutions (True = pass). FP rate = failed / total."""
    if not verdicts:
        return 0.0
    rejected = sum(1 for v in verdicts if not v)
    return rejected / len(verdicts)
