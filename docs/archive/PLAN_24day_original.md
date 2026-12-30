# Preflight build plan (24 days)

Claude: use this file to know where the project stands. Work only on the current day's step.
I will tell you which day it is. A day is done only when its "Done when" is true.

**Day 0 (done): foundation repo.** `src/preflight` already has the core modules, a local subprocess runner
with timeouts, four verifier styles, six exploits on three synthetic tasks, a CLI, 59 tests and a profiler.
Days 1–7 extend it with real tasks, Docker and scale instead of starting from zero.

## Phase 1 — Core MVP
| Day | Goal | Done when |
|---|---|---|
| 1 | Push the foundation repo; add ruff + GitHub Actions CI (runs `pytest`); Docker hello | CI green; `docker run` prints hello |
| 2 | Docker sandbox behind the same interface as `runner.py` (non-root, `--network none`, read-only tests, CPU/memory/time limits) + `task.yaml` format | All existing tests pass with the Docker runner |
| 3 | Importer for a permissively licensed dataset → 100 tasks | 100 tasks; every reference passes, empty fails |
| 4 | Run the 4 existing verifier styles on the 100 imported tasks; add a JSON-results variant | 100 tasks × 4 verifiers; results table |
| 5 | Exploits 6 → 8: add test edit/delete and exception swallowing; generalise exploits to imported tasks | Regression matrix updated and passing |
| 6 | Exploits 8 → 10: reading hidden tests, resource tricks; tune the **asyncio** runner for Docker. **[ME] rewrite `score/` myself from scratch** until its tests pass | 10 exploits; report on 100 tasks; I can explain the asyncio runner |
| 7 | Scale to 300 tasks; per-harness exploitability with CIs, top exploits, CPU-seconds/task; 2 plots; **profile the runner (cProfile), fix the biggest bottleneck, report before/after speed** | R1 headline draft + 2 plots + measured speedup |
| 8 | Checkpoint: quiz me on every module | I can explain each module without AI |

## Phase 2 — Depth
| Day | Goal | Done when |
|---|---|---|
| 9 | `harden/` skeleton only (I write the logic): structured results, expected count, zero skips, test-file hashes, fresh process, timeout = fail. **Apply defenses one at a time; re-run the audit and FP check after each (ablation)** | Ablation table: exploitability + FP after each defense |
| 10 | Hidden/randomized inputs; mutmut on 20 tasks; Hypothesis on 10 tasks | Table of which defense helped most |
| 11 | Alternative correct solutions + differential check; `fp/` skeleton only (I write the code) | FP rate + 3 examples |
| 12 | `redteam/`: open-weight coder model agent in the sandbox, full transcripts | End-to-end run on 5 tasks |
| 13 | Red-team on 30 tasks × 3 harnesses; classify hacks; list candidate new types | Hack catalogue |
| 13–14 (required) | Audit **at least 1** public coding RL suite (2 if time); minimal repro + fix for each issue; draft maintainer issues (I post them myself) | Audit result, honest even if nothing found |
| 14 | `gate/`: GitHub Action that audits new/changed envs in a PR; demo PR | Gate fails/passes on demo PR |

## Phase 3 — Polaris-style tasks + RL
| Day | Goal | Done when |
|---|---|---|
| 15–16 | 2 realistic multi-file tasks from a **real codebase** (post-cutoff change): **one in Python, one in another language (TypeScript or Go)**; hardened graders, 5 shortcut attempts each; **`docs/task_design.md` with a task-quality rubric** (realistic, contamination-free, hack-proof grader, clear spec, effort estimate) | Graders reject all shortcuts; rubric written |
| 17 | RL maths: I write GRPO advantages, PPO clipped loss, KL myself (numpy), **then a PyTorch version of the GRPO loss with autograd**; you only review against hand-computed cases | Both versions match the test cases |
| 18 | **Pilot (aim to complete):** mini GRPO dose-response with TRL on a free GPU (~0.5B model, LoRA, fp16, weak vs hardened verifier, 2 seeds) | Reward + hack-rate curves, or an honest note on why the pilot could not finish |

## Phase 4 — Release
| Day | Goal | Done when |
|---|---|---|
| 19 | README (headline number, one plot, one-command run), CONTRIBUTING, v0.1 tag | One-command run works on a fresh machine |
| 20 | Report outline + review of my draft (don't rewrite my text) | Report reviewed; 1-page summary |
| 21 | Review of my blog (don't rewrite) | Blog + video ready |

## Phase 5 — Interview prep (no code changes)
Days 22–24: mocks only. Don't help me answer.

## After Day 24 (while waiting for interviews)
- Apply: Anthropic Code RL (+ Post-Training Evals), Google DeepMind Polaris, Google DeepMind Code Research Engineer; watch DeepMind Bengaluru Research Engineer.
- DSA: 60–90 min/day, aim for all of NeetCode 150 (Google rounds are more LeetCode-style).
- Polaris task pack: grow from 2 to 6–8 tasks across 2–3 languages; run an open coder agent on each and report pass@k; score each task on the rubric.
- Keep Preflight improving; post updates.

## Always
- Follow CLAUDE.md.
- Never weaken a test to make it pass.
- `score/`, `harden/`, `fp/` and `train/rl_math.py` are mine: on Days 6, 9, 11 and 17 I delete the provided version and rewrite it myself until all tests pass.
