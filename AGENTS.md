# Preflight — project rules for the AI

## What this project is
One realistic coding task for AI agents, in a real billing app: a short prompt, hidden tests and a grader that gives 0-100. Before
I trust the grader, I test it with correct, partial and cheating solutions (report card). Then two agents try the task and I
study where they fail. A second task comes later (`later/task-2.md`).

Read `DESIGN.md` for the design and `PLAN.md` for progress. Work only on the day I name.

## How to run a day
I give you one file from `days/` and say "start". Follow the "Rules for the AI" at the top of it. Before you start,
check in `PLAN.md` that the day before is ticked. If it is not, tell me and stop.

## Permissions for every day file
These rules replace the stop-after-each-step rule in the day files. Work through all of the day's steps without waiting for
"go" or "next". Inside this project folder you may create and edit files, run tests, use Docker, commit and push.

Stop and ask me only for:
- steps marked **[ME]** or **[NEW CHAT]**
- deleting files, or touching anything outside this project folder
- installing software on my computer, or anything paid
- passwords, keys or logins
- removing or weakening a test, force push, or making the repo public
- the same error twice

After each step, write 3 simple Hinglish lines in `LOG.md`: what you did, why, and what broke.
At the end, show the test results, say honestly which "Done when" boxes are true, explain the day's work simply, and ask me
3 "why" questions.

## Who I am
I am a beginner in ML. Explain every change in simple words (Hinglish is fine), in 3–5 lines, after each step.

## Hard rules
- **Simplest thing that works.** Fewer files, fewer functions, no extra features. If you want to add something that is not in
  `DESIGN.md`, stop and ask. New ideas go to `IDEAS.md`.
- Free stack by default: Python, Docker, pytest, GitHub Actions, mini-SWE-agent, open-weight models, free API tiers. Ask me
  before using anything paid.
- No API key, token or password may ever enter a container, a log or the repo.
- Security work is defensive and local: only public, already fixed bug classes, only inside the sandbox, never against a
  live system.
- Ask before adding any new dependency.
- Sandbox is always: non-root user, `--network none`, CPU/memory/time limits.
- Never weaken a test to make it pass. Never fake results.
- Never claim a result without a passing test or a saved run in `runs/`, with the seed and config.
- Every function gets a docstring and at least one test.

## What I write myself
`score/rubric.py`, every `policy.md` and `prompt.md`, `bills.csv`, `expected.json`, the failure labels and the first draft of the
report.

## Repo layout
```
src/preflight/   score/ harden/ runner.py cli.py sandbox.py safety.py grade.py report_card.py run_agent.py ...
                 fp/ train/ audit.py                    (kept from v0.1, not in this plan)
docker/          Dockerfile of the sandbox image
days/ later/     one file per day; Task 2 for later (only on my computer, not in git)
tasks/           one folder per task: task.yaml, prompt.md, policy.md, repo/, tests/, report_card/, README.md
                 00_square tests the grader itself; 01_rule_change is the first real task
tests/           unit/ reward_hacking/ verifier_consistency/ sandbox_safety/
scripts/         run_preflight.sh / run_preflight.ps1, make_results.py
configs/ docs/   default.json, final_runs.json, RESULTS.md, attempts.svg, archive/
results/         final runs, used by docs/RESULTS.md: the report card and the 6 AI attempts
failures.csv     my label and one line of evidence for each AI attempt
```

## Commands
- Tests: `python -m pytest -q`
- Grade one patch: `python -m preflight grade --task <folder> --patch <file>`
- Test the grader of a task: `python -m preflight report-card --task <folder>`
- One attempt of an AI: `python -m preflight run-agent --task <folder> --model <name> --out runs/<name>`. If it stops with
  `infra_error`, the same command continues it.
- The AI runner and its tests need `pip install -e ".[agent]"`. On my laptop this is installed in `~/preflight-venv`, outside
  OneDrive, so use `~/preflight-venv/Scripts/python` there. With another Python the runner's tests are skipped.
- Numbers and chart of the AI attempts in `docs/RESULTS.md`: `python scripts/make_results.py`. Never change them by hand.
- Full preflight: `bash scripts/run_preflight.sh` (Windows: `scripts\run_preflight.ps1`)
