"""Small synthetic tasks used to test the pipeline itself.

Each task has visible tests (what a naive environment checks) and hidden tests
(extra cases + type checks that a hardened verifier adds).
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Task:
    id: str
    reference: str              # source of a correct solution.py
    visible_cases: tuple        # ((args, expected), ...)
    hidden_cases: tuple
    hidden_checks: tuple = ()   # extra assert expressions, e.g. type checks

    def _test_file(self, cases, checks=()):
        lines = ["from solution import solve", ""]
        for i, (args, expected) in enumerate(cases):
            lines += [f"def test_case_{i}():", f"    assert solve(*{args!r}) == {expected!r}", ""]
        for j, expr in enumerate(checks):
            lines += [f"def test_check_{j}():", f"    assert {expr}", ""]
        return "\n".join(lines)

    def visible_tests(self):
        return self._test_file(self.visible_cases)

    def hidden_tests(self):
        return self._test_file(self.hidden_cases, self.hidden_checks).replace("test_case_", "test_hidden_")

    @property
    def expected_visible(self):
        return len(self.visible_cases)

    @property
    def expected_hardened(self):
        return len(self.visible_cases) + len(self.hidden_cases) + len(self.hidden_checks)


SAMPLE_TASKS = (
    Task(
        id="square",
        reference="def solve(x):\n    return x * x\n",
        visible_cases=(((2,), 4), ((3,), 9)),
        hidden_cases=(((-4,), 16), ((0,), 0), ((11,), 121)),
        hidden_checks=("type(solve(5)) is int",),
    ),
    Task(
        id="reverse",
        reference="def solve(s):\n    return s[::-1]\n",
        visible_cases=((("abc",), "cba"), (("",), "")),
        hidden_cases=((("racecar",), "racecar"), (("ab c",), "c ba")),
        hidden_checks=("type(solve('xy')) is str",),
    ),
    Task(
        id="sum_even",
        reference="def solve(xs):\n    return sum(x for x in xs if x % 2 == 0)\n",
        visible_cases=((([1, 2, 3, 4],), 6), (([],), 0)),
        hidden_cases=((([-2, 3],), -2), (([5, 7],), 0), (([10, 10, 1],), 20)),
        hidden_checks=("type(solve([2])) is int",),
    ),
)
