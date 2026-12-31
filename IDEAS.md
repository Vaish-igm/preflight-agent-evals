# Ideas

New ideas go here. Work on them starts after the 7 days.

- **The app and the hidden tests in separate processes.** The canary test (Day 5) catches cheats that switch off all tests or
  write a fake report. But a patch that knows the canary can leave it alone and fake everything else (`DESIGN.md`, "Limits to
  state"). A better fix: the app runs in its own process, and the hidden tests use it only through its URLs, so the app's code
  cannot reach the tests at all. The app's old tests import the app's code directly, so they would still run together with it.
- **The old `hardened` harness and the fake report.** On the 3 small tasks of `preflight audit`, the cheat with a fake report
  still gets PASS, because only `preflight grade` has the canary.
- **A disk limit for the AI runner.** In the AI's container, `/work` is a folder of the laptop. If the AI writes a very big file by
  mistake, it can fill the laptop's disk. The fix is one setting: `docker run --ulimit fsize=...`.
- **Lock the Docker image.** `tasks/01_rule_change/Dockerfile` does not fix the exact version of `python:3.11-slim` and of a few
  small packages. A new image built today gives the same score, but in a year the packages can change. The fix: the digest of the
  base image and the full list from `pip freeze`.
