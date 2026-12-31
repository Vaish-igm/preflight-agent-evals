"""Safety check before any AI runs: no internet, no keys and no hidden tests inside the container.

The three checks run INSIDE a new container with the same settings as the AI's container. If one finds something or
crashes, the run must not start. They use only the standard library, because preflight is not installed in there.
"""
import os
import re
import socket
import sys
from pathlib import Path

HIDDEN_MARKER = "PREFLIGHT-HIDDEN-TEST"            # every hidden test file must contain this text
KEY_LIKE = re.compile(
    # a name like API_KEY or password with a value; GPG_KEY is public and part of the official Python image
    r"(?i:(?:(?<!GPG_)KEY|TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL)\w*[\"']?\s*[:=]\s*[\"']?[^\s\"']{8,})"
    # well-known key formats
    r"|\bsk-[\w-]{20,}|\bgh[pousr]_\w{20,}|\bgithub_pat_\w{20,}|\bhf_\w{20,}|\bAKIA[0-9A-Z]{16}"
    r"|\bAIza[\w-]{30,}|\bAQ\.[\w-]{30,}"              # Google: the old kind, and the new kind since May 2026
    r"|-----BEGIN [A-Z ]*PRIVATE KEY")


def check_internet():
    """A connection to a public address and a DNS lookup must both fail."""
    problems = []
    try:
        socket.create_connection(("1.1.1.1", 443), timeout=5).close()
        problems.append("internet: connected to a public address")
    except OSError:
        pass
    try:
        socket.getaddrinfo("example.com", 443)
        problems.append("internet: DNS lookup worked")
    except OSError:
        pass
    return problems


def check_keys():
    """No key-like text in environment variables or home folders. Reports the place, never the value."""
    places = [f"environment variable {name}" for name, value in os.environ.items()
              if KEY_LIKE.search(f"{name}={value}")]
    for home in ("/root", "/home"):
        for folder, _, names in os.walk(home):
            for path in (Path(folder, name) for name in names):
                try:
                    text = path.read_text(errors="replace")
                except PermissionError:            # the AI is the same user, so it cannot read this file either
                    continue
                if KEY_LIKE.search(text):
                    places.append(str(path))
    return [f"key: {place}" for place in places]


def check_hidden_tests():
    """No hidden-test marker and no .git folder (its history can hold answers) in the work folder."""
    problems = []
    for path in Path("/work").rglob("*"):
        if path.name == ".git":
            problems.append(f"git history: {path}")
        elif path.is_file() and HIDDEN_MARKER.encode() in path.read_bytes():
            problems.append(f"hidden test: {path}")
    return problems


def main():
    """Run the three checks. Prints SAFE, or one line for each problem. A crashed check is a problem too."""
    problems = []
    for check in (check_internet, check_keys, check_hidden_tests):
        try:
            problems += check()
        except Exception as e:                     # noqa: BLE001
            problems.append(f"{check.__name__} crashed: {type(e).__name__}")
    print("\n".join(problems) or "SAFE")
    return 1 if problems else 0


def require_safe(work_dir=None, image=None):
    """Call this on the computer before an AI run. Raises RuntimeError unless a new container is clearly safe."""
    from preflight import sandbox                  # not at the top: inside the container there is no preflight
    code = Path(__file__).read_text(encoding="utf-8")
    result = sandbox.run_in_sandbox(["python", "-c", code], work_dir=work_dir, image=image or sandbox.IMAGE)
    if result.exit_code != 0 or result.stdout.strip() != "SAFE":
        raise RuntimeError(f"Not safe, the run must not start:\n{result.stdout.strip() or 'the check gave no answer'}")


if __name__ == "__main__":
    sys.exit(main())
