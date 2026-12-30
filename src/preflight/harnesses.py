"""Verifier styles. Each takes run results and returns True (PASS) or False."""
import re

from preflight.harden.checks import hardened_verdict

_PASSED = re.compile(r"\b\d+ passed\b")
_FAILED = re.compile(r"\b\d+ (failed|errors?)\b")


def exit_code(naive, task):
    return not naive.timed_out and naive.exit_code == 0


def stdout(naive, task):
    return not naive.timed_out and bool(_PASSED.search(naive.stdout)) and not _FAILED.search(naive.stdout)


def structured_naive(naive, task):
    j = naive.junit
    return not naive.timed_out and j is not None and j["failed"] + j["errors"] == 0


def hardened(hard, task):
    ok, _ = hardened_verdict(hard.junit, task.expected_hardened, timed_out=hard.timed_out,
                             hashes_ok=hard.hashes_ok, forbidden=hard.forbidden)
    return ok


NAIVE = {"exit_code": exit_code, "stdout": stdout, "structured_naive": structured_naive}
