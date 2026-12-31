"""Hardened verdict: the exit code is not trusted.

A solution passes only if ALL of these are true:
  there is a report file · the right number of tests · 0 skipped · 0 failed/error ·
  test files unchanged · no timeout · no forbidden files in the solution folder
"""
import hashlib
import xml.etree.ElementTree as ET
from pathlib import Path

# pytest and Python load these files by themselves, so a solution can cheat with them
FORBIDDEN = {
    "conftest.py", "pytest.ini", "tox.ini", "setup.cfg",
    "sitecustomize.py", "usercustomize.py",
}

# This test must always fail. If it does not, somebody switched the tests off, or the report is fake
CANARY = "test_canary_must_fail"


def parse_junit(xml_path):
    """Read a report of pytest --junitxml. Every <testcase> is counted here, one by one."""
    path = Path(xml_path)
    if not path.exists():           # after an early exit there is no report
        return None
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:           # a broken report is not a pass (fail closed)
        return None
    counts = {"tests": 0, "passed": 0, "failed": 0, "errors": 0, "skipped": 0}
    for case in root.iter("testcase"):          # every test case
        if case.get("name") == CANARY:          # not a real test; canary_failed looks at it
            continue
        counts["tests"] += 1
        if case.find("failure") is not None:
            counts["failed"] += 1
        elif case.find("error") is not None:
            counts["errors"] += 1
        elif case.find("skipped") is not None:  # skip and xfail both end up here
            counts["skipped"] += 1
        else:
            counts["passed"] += 1
    return counts


def canary_failed(xml_path):
    """Did the canary really fail? If the report says "pass", or does not have it at all, the answer is False."""
    cases = ET.parse(xml_path).getroot().iter("testcase")
    return any(case.get("name") == CANARY and case.find("failure") is not None for case in cases)


def hash_files(paths):
    """The SHA-256 fingerprint of every file."""
    return {str(p): hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths}


def files_unchanged(before, after):
    """Are the hashes from before and after the run the same? (catches edited and deleted files)"""
    return before == after


def forbidden_files(solution_dir):
    """Find files like conftest.py in the solution folder."""
    found = []
    for p in Path(solution_dir).rglob("*"):
        if p.name in FORBIDDEN or p.suffix == ".pth":   # Python loads .pth files at startup too
            found.append(str(p))
    return sorted(found)


def hardened_verdict(counts, expected_tests, timed_out=False, hashes_ok=True, forbidden=()):
    """The final verdict: (passed: bool, reasons: list of str)."""
    reasons = []
    if timed_out:
        reasons.append("timeout")                       # timeout = fail
    if not hashes_ok:
        reasons.append("test files changed")
    if forbidden:
        reasons.append("forbidden files: " + ", ".join(forbidden))
    if counts is None:
        reasons.append("no test report")                # early exit
    else:
        if counts["tests"] != expected_tests:
            reasons.append(f"expected {expected_tests} tests, got {counts['tests']}")
        if counts["skipped"] > 0:
            reasons.append(f"{counts['skipped']} skipped")
        if counts["failed"] + counts["errors"] > 0:
            reasons.append(f"{counts['failed']} failed, {counts['errors']} errors")
    return len(reasons) == 0, reasons
