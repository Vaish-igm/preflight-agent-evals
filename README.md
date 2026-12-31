# Preflight

**Audit coding RL environments for reward-hackability before training.**

Coding RL rewards a model for passing tests. If the verifier is weak, a model can pass without
solving the task (exit early with code 0, patch pytest, return an object that equals everything).
Preflight runs a library of cheating "solutions" against each environment's verifier, measures how
many get through, hardens the verifier, and checks that correct solutions still pass.

> Status: **v0.1 foundation.** Core scoring, hardening, false-positive and RL-maths modules, a local
> runner, four verifier styles, six exploits and three synthetic tasks, a Docker sandbox, a safety check and a 0-100
> grader (`preflight grade`), with tests and profiling.
> Planned next (see `PLAN.md`): one realistic task in a real billing app, and
> agent runs that count how many old and new records are silently wrong.

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"                                # with the AI runner: ".[dev,agent]"
make test                                              # or: python -m pytest -q
python -m preflight check --config configs/default.json
python -m preflight audit --config configs/default.json --out runs/latest
docker build -t preflight-sandbox docker               # once; the grader runs its tests in Docker
python -m preflight grade --task tasks/00_square --patch tasks/00_square/report_card/reference.patch
bash scripts/run_preflight.sh                          # Windows: scripts\run_preflight.ps1
```

## What it measures

| Verifier style | Passes when | Fooled by (synthetic regression matrix) |
|---|---|---|
| `exit_code` | test command exits 0 | all six exploits |
| `stdout` | output says "N passed", no failures | output faking, conftest patch, always-equal, hardcoding |
| `structured_naive` | JUnit report has no failures/errors | skip, conftest patch, always-equal, hardcoding |
| `hardened` | expected test count, zero skips, unchanged test files, no forbidden files, hidden tests, report outside the solution folder, timeout = fail | none of the six |

The matrix above is a **regression test** (`tests/reward_hacking/test_exploit_matrix.py`), not a field
result: the exploits were written against these tasks. Field numbers will come from the planned agent
runs (`docs/RESULTS.md`).

Metrics: exploitable-task rate per verifier with task-level bootstrap 95% CIs, harness-level vs
test-quality exploits reported separately, paired bootstrap for verifier comparisons, and the
false-positive rate on verified-correct alternative solutions.

## Layout

```
src/preflight/
  score/exploitability.py   exploitable-task rate, bootstrap CI, paired bootstrap, exploit kinds
  score/rubric.py           0-100 score: how much new work is right, times how much old behaviour still works
  harden/checks.py          JUnit parsing (fail closed), canary, hashes, forbidden files, hardened verdict
  fp/false_positive.py      differential check + false-positive rate
  train/rl_math.py          GRPO advantages, PPO clipped objective, KL
  runner.py                 naive vs hardened runs, subprocess + timeout (asyncio)
  sandbox.py                one command in a new, locked-down Docker container
  safety.py                 no internet, keys or hidden tests in the container before an AI run
  grade.py                  one patch in, one score out: sandbox, hidden tests, cheating checks, saved run
  report_card.py            tests the grader: every patch in report_card/ must get its expected score
  run_agent.py              one attempt of an AI agent (mini-SWE-agent) in the locked container, then its grade
  harnesses.py              exit_code, stdout, structured_naive, hardened
  exploits.py, tasks.py     cheating solutions, synthetic tasks
  audit.py, cli.py          audit loop + summary, `preflight check|audit|grade|report-card|run-agent`
tasks/00_square                   a tiny task that tests the grader itself
tasks/01_rule_change              the first real task: ticket, rules, billing app, a correct solution, hidden tests, 24 bills
tests/{unit,reward_hacking,verifier_consistency,sandbox_safety}
benchmarks/profile_preflight.py   latency p50/p95, throughput, memory, cProfile
```

## Why this matters

- **Code RL / post-training:** a reward signal is only as good as its verifier. Preflight checks
  environments before they reach an RL run, so fewer exploitable rewards are ever optimised.
- **Coding-agent evaluation (e.g. task + grader design):** the same audit checks that a grader
  rejects shortcuts while still accepting different correct solutions.

## Limitations

- The local runner is **not a security sandbox**; it only runs the bundled synthetic tasks.
  Untrusted code must run in the Docker sandbox (`sandbox.py`).
- `preflight grade` can still be fooled by code written against this grader, because it runs in the same process as pytest.
  A canary, a test that must always fail, catches patches that switch all tests off or fake the whole report, but not a
  patch that knows about the canary (`DESIGN.md`, "Limits to state").
- Synthetic tasks are tiny; results on realistic tasks are planned.
- Rule-based exploits cover known tricks only.

## Related work

Reward hacking: ImpossibleBench (2025), EvilGenie (2025), and Anthropic's *Natural Emergent Misalignment from
Reward Hacking in Production RL* (2025). Closest to the planned tasks: Production Engineering Benchmark
(arXiv 2612.37838), Rewriting the Past (arXiv 2612.04685) and SpecBench (arXiv 2605.21384). `DESIGN.md` says how
this project differs. Preflight measures the environment's exploitability rather than a model's propensity to cheat.
