import subprocess
from pathlib import Path

import pytest

from preflight.audit import run_audit
from preflight.config import Config
from preflight.sandbox import IMAGE
from preflight.tasks import SAMPLE_TASKS


@pytest.fixture(scope="session")
def audit():
    """One full audit of the synthetic tasks, shared by the slower test groups."""
    return run_audit(SAMPLE_TASKS, Config(seed=0, timeout_s=30, concurrency=4).validate())


@pytest.fixture(scope="session")
def sandbox_image():
    """Build the sandbox image once. Skips the test when Docker is not running."""
    try:
        running = subprocess.run(["docker", "version"], capture_output=True, timeout=30).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        running = False
    if not running:
        pytest.skip("Docker is not running")
    folder = Path(__file__).resolve().parents[1] / "docker"
    build = subprocess.run(["docker", "build", "-q", "-t", IMAGE, str(folder)], capture_output=True)
    assert build.returncode == 0, "docker build failed: " + build.stderr.decode(errors="replace")
    return IMAGE
