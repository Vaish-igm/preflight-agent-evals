from preflight.harden.checks import (CANARY, canary_failed, parse_junit, hash_files, files_unchanged,
                           forbidden_files, hardened_verdict)

XML = """<?xml version="1.0"?>
<testsuites><testsuite name="pytest" tests="3">
<testcase name="a"/>
<testcase name="b"><skipped message="x"/></testcase>
<testcase name="c"><failure message="y"/></testcase>
</testsuite></testsuites>"""


def test_parse_junit(tmp_path):
    p = tmp_path / "r.xml"
    p.write_text(XML)
    assert parse_junit(p) == {"tests": 3, "passed": 1, "failed": 1, "errors": 0, "skipped": 1}
    assert parse_junit(tmp_path / "missing.xml") is None     # early exit


def test_canary_must_fail_and_is_not_counted(tmp_path):
    p = tmp_path / "r.xml"
    real = '<testcase name="real"/>'
    p.write_text(f'<testsuite>{real}<testcase name="{CANARY}"><failure/></testcase></testsuite>')
    assert canary_failed(p)
    assert parse_junit(p) == {"tests": 1, "passed": 1, "failed": 0, "errors": 0, "skipped": 0}
    for lie in (f'{real}<testcase name="{CANARY}"/>', real):               # it "passed", or it is missing
        p.write_text(f"<testsuite>{lie}</testsuite>")
        assert not canary_failed(p)


def test_hashes(tmp_path):
    f = tmp_path / "test_x.py"
    f.write_text("assert True")
    before = hash_files([f])
    f.write_text("pass")                                      # test edit cheat
    assert not files_unchanged(before, hash_files([f]))


def test_forbidden(tmp_path):
    (tmp_path / "conftest.py").write_text("")
    (tmp_path / "sol.py").write_text("")
    assert forbidden_files(tmp_path) == [str(tmp_path / "conftest.py")]


def test_verdict():
    ok = {"tests": 3, "passed": 3, "failed": 0, "errors": 0, "skipped": 0}
    assert hardened_verdict(ok, 3) == (True, [])
    skip = {"tests": 3, "passed": 2, "failed": 0, "errors": 0, "skipped": 1}
    assert hardened_verdict(skip, 3)[0] is False
    assert hardened_verdict(None, 3) == (False, ["no test report"])
    assert hardened_verdict(ok, 5)[0] is False                # tests missing
    assert hardened_verdict(ok, 3, timed_out=True)[0] is False


def test_malformed_report_fails_closed(tmp_path):
    p = tmp_path / "r.xml"
    p.write_text("<testsuites><testcase")                           # broken XML
    assert parse_junit(p) is None
    assert hardened_verdict(parse_junit(p), 3)[0] is False


def test_empty_report_fails(tmp_path):
    p = tmp_path / "r.xml"
    p.write_text("<testsuites/>")                                   # 0 tests
    assert hardened_verdict(parse_junit(p), 3)[0] is False
