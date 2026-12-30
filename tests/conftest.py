import pytest

from preflight.audit import run_audit
from preflight.config import Config
from preflight.tasks import SAMPLE_TASKS


@pytest.fixture(scope="session")
def audit():
    """One full audit of the synthetic tasks, shared by the slower test groups."""
    return run_audit(SAMPLE_TASKS, Config(seed=0, timeout_s=30, concurrency=4).validate())
