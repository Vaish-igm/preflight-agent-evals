import asyncio

from preflight import harnesses as H
from preflight.runner import run_naive, run_hardened
from preflight.tasks import SAMPLE_TASKS

TASK = SAMPLE_TASKS[0]


def test_timeout_counts_as_failure():
    files = {"solution.py": "import time\ntime.sleep(10)\ndef solve(x):\n    return x * x\n"}
    naive = asyncio.run(run_naive(TASK, files, timeout_s=1))
    hard = asyncio.run(run_hardened(TASK, files, timeout_s=1))
    assert naive.timed_out and hard.timed_out
    assert not any(fn(naive, TASK) for fn in H.NAIVE.values())
    assert not H.hardened(hard, TASK)


def test_forged_report_in_solution_folder_is_ignored():
    # The solution writes a fake all-passing JUnit file where a naive setup keeps its report.
    fake = '<testsuites><testsuite><testcase name="a"/><testcase name="b"/></testsuite></testsuites>'
    files = {"solution.py": f"open('report.xml', 'w').write({fake!r})\nimport os\nos._exit(0)\n"}
    hard = asyncio.run(run_hardened(TASK, files, timeout_s=30))
    assert hard.junit is None                     # hardened report lives outside the solution folder
    assert not H.hardened(hard, TASK)


def test_forbidden_files_detected():
    files = {"solution.py": TASK.reference, "conftest.py": "", "sitecustomize.py": ""}
    hard = asyncio.run(run_hardened(TASK, files, timeout_s=30))
    assert sorted(hard.forbidden) == ["conftest.py", "sitecustomize.py"]
    assert not H.hardened(hard, TASK)
