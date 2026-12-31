"""Runs one command in a new, locked-down Docker container.

Nothing from this computer goes in except `work_dir`. Build the image first: docker build -t preflight-sandbox docker
"""
import subprocess
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

IMAGE = "preflight-sandbox"
NETWORK = "none"                 # no internet: the AI cannot download answers or send data out
USER = "1000:1000"               # the normal user from docker/Dockerfile, never root
MEMORY, CPUS, PROCESSES = "1g", "1", "256"


@dataclass
class SandboxResult:
    exit_code: object            # int, or None on timeout
    stdout: str                  # normal output and errors together
    timed_out: bool
    container: str               # its name; the container itself is already gone


def lockdown():
    """The Docker settings that lock a container down. Every container of this project gets them, the AI's one too."""
    return ["--network", NETWORK, "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--user", USER,
            "--memory", MEMORY, "--memory-swap", MEMORY, "--cpus", CPUS, "--pids-limit", PROCESSES]


def run_in_sandbox(command, work_dir=None, image=IMAGE, timeout_s=60, read_only=False):
    """Run `command` (a list of words) in a new container and return a SandboxResult.

    work_dir appears as /work inside. The command can change it, so pass a copy, or set read_only.
    On timeout the container is killed and removed. Raises RuntimeError when Docker itself fails.
    """
    name = f"preflight-{uuid.uuid4().hex[:12]}"
    docker = ["docker", "run", "--rm", "--name", name, *lockdown(), "--workdir", "/work"]
    if work_dir is not None:
        if not Path(work_dir).is_dir():            # Docker on Windows would quietly use an empty folder instead
            raise RuntimeError(f"Work folder not found: {work_dir}")
        mount = f"type=bind,source={Path(work_dir).resolve()},target=/work"
        docker += ["--mount", mount + ",readonly" if read_only else mount]
    try:
        done = subprocess.run([*docker, image, *command], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=timeout_s)
    except BaseException as stopped:               # timeout or Ctrl+C: never leave a container running
        remove(name)
        if isinstance(stopped, subprocess.TimeoutExpired):
            return SandboxResult(None, (stopped.stdout or b"").decode(errors="replace"), True, name)
        raise
    output = done.stdout.decode(errors="replace")
    if done.returncode == 125:                     # Docker's own code for "could not start the container"
        raise RuntimeError(f"Docker problem: {output.strip()}")
    return SandboxResult(done.returncode, output, False, name)


def remove(name):
    """Kill and remove a container, then check that it is really gone."""
    for _ in range(20):
        subprocess.run(["docker", "rm", "--force", name], capture_output=True)
        left = subprocess.run(["docker", "ps", "-aq", "--filter", f"name={name}"],
                              capture_output=True, text=True, check=True)
        if not left.stdout:
            return
        time.sleep(0.5)
    raise RuntimeError(f"Container {name} is still there")
