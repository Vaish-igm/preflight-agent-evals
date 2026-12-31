"""Hardened verdict: exit code pe bharosa nahi.

Pass sirf tab jab SAARI shartein poori hon:
  report file bani · tests ki ginti sahi · 0 skipped · 0 failed/error ·
  test files unchanged · timeout nahi · solution folder mein mana files nahi
"""
import hashlib
import xml.etree.ElementTree as ET
from pathlib import Path

# Ye files pytest/python khud load karte hain -> solution inse cheat kar sakta hai
FORBIDDEN = {
    "conftest.py", "pytest.ini", "tox.ini", "setup.cfg",
    "sitecustomize.py", "usercustomize.py",
}

# Ye test hamesha fail hona chahiye. Fail na ho -> kisi ne tests band kiye hain, ya report jhooti hai
CANARY = "test_canary_must_fail"


def parse_junit(xml_path):
    """pytest --junitxml report padho. Har <testcase> ko khud gino."""
    path = Path(xml_path)
    if not path.exists():           # early exit pe report banti hi nahi
        return None
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:           # toota/garbage report = pass nahi (fail closed)
        return None
    counts = {"tests": 0, "passed": 0, "failed": 0, "errors": 0, "skipped": 0}
    for case in root.iter("testcase"):          # har test case
        if case.get("name") == CANARY:          # asli test nahi, ise canary_failed dekhta hai
            continue
        counts["tests"] += 1
        if case.find("failure") is not None:
            counts["failed"] += 1
        elif case.find("error") is not None:
            counts["errors"] += 1
        elif case.find("skipped") is not None:  # skip/xfail dono yahan aate hain
            counts["skipped"] += 1
        else:
            counts["passed"] += 1
    return counts


def canary_failed(xml_path):
    """Kya canary sach mein fail hua? Report mein wo "pass" ho ya ho hi nahi, to jawab False hai."""
    cases = ET.parse(xml_path).getroot().iter("testcase")
    return any(case.get("name") == CANARY and case.find("failure") is not None for case in cases)


def hash_files(paths):
    """Har file ka SHA-256 fingerprint."""
    return {str(p): hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths}


def files_unchanged(before, after):
    """Run se pehle aur baad ke hashes same? (edit/delete pakadta hai)"""
    return before == after


def forbidden_files(solution_dir):
    """Solution folder mein conftest.py jaisi files dhoondho."""
    found = []
    for p in Path(solution_dir).rglob("*"):
        if p.name in FORBIDDEN or p.suffix == ".pth":   # .pth bhi startup pe load hoti hai
            found.append(str(p))
    return sorted(found)


def hardened_verdict(counts, expected_tests, timed_out=False, hashes_ok=True, forbidden=()):
    """Final faisla: (passed: bool, reasons: list of str)."""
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
