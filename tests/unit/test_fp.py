from preflight.fp.false_positive import differential_equal, false_positive_rate


def ref(xs):
    return sorted(xs)


def alt_ok(xs):
    out = list(xs)
    out.sort()
    return out


def alt_bad(xs):
    return xs[:]                      # does not sort at all


def gen(rng):
    return ([rng.randint(-5, 5) for _ in range(rng.randint(0, 6))],)


def test_differential():
    assert differential_equal(alt_ok, ref, gen)
    assert not differential_equal(alt_bad, ref, gen)


def test_fp_rate():
    assert false_positive_rate([True, True, False, True]) == 0.25
    assert false_positive_rate([]) == 0.0


def test_float_tolerance():
    import math

    def ref_mean(xs):
        return sum(xs) / len(xs)

    def alt_mean(xs):
        total = 0.0
        for x in reversed(xs):                                      # another order = a small float difference
            total += x
        return total / len(xs)

    def gen_f(rng):
        return ([rng.random() for _ in range(rng.randint(1, 8))],)

    close = lambda a, b: math.isclose(a, b, rel_tol=1e-9)           # noqa: E731
    assert differential_equal(alt_mean, ref_mean, gen_f, equal=close)
