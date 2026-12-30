# Preflight — technical design

Preflight audits coding RL environments for reward hacking before they are used in training.
It measures how easily each environment's verifier accepts a wrong solution, hardens the verifier,
checks that correct solutions still pass, and ships a CI gate for environment authors.

## Status

| Part | State |
|---|---|
| Core modules (score, harden, fp, rl_math), CLI, config, logging | Built, tested |
| Local runner, 4 verifier styles, 6 exploits, 3 synthetic tasks | Built, tested (not a security sandbox) |
| Profiling (latency, throughput, memory, cProfile) | Built |
| Docker sandbox, dataset importer, 10 exploits, red-team, CI gate, GRPO pilot, Polaris tasks | Planned (PLAN.md) |

## Goals (four results)

| ID | Result | Target claim | Priority |
|---|---|---|---|
| R1 | Controlled audit at scale + field audit | "Across N public coding tasks run under Preflight's three harness styles, X% (95% CI) accept at least one exploit; top exploit types are A, B, C." Plus field evidence from at least one public coding RL suite. | Must |
| R2 | Dose-response pilot | "Does a weaker verifier lead a small model to hack earlier or more often?" Reported even if the result is null. | Should (pilot) |
| R3 | New hack types | "The red-team agent found hack types not covered by known taxonomies," with a minimal repro, or an honest frequency map if none. | Should |
| R4 | CI gate | A gate for environment authors with cost per audit, throughput, and false-positive rate. | Should |

## Related work (cite, don't overclaim)

| Work | What it measures | How Preflight differs |
|---|---|---|
| ImpossibleBench (Zhong, Raghunathan, Carlini, 2025) | A model's propensity to exploit tests (pass rate on impossible tasks) | Measures the environment/verifier's exploitability, by harness style, and its effect on training |
| EvilGenie (2025) | A reward-hacking benchmark and detectors | Not a benchmark: an audit + hardening + CI gate that runs on any environment |
| Anthropic, "Natural Emergent Misalignment from Reward Hacking in Production RL" (2025) | Consequences of learned hacking and mitigations | Automated, measurable tooling for the "prevent hacking" mitigation, plus a small dose-response pilot |

## Architecture

```
preflight/
  importers/   public datasets -> common task format
  envs/        task.yaml, code snapshot, reference solution, tests (visible + hidden)
  sandbox/     Docker runner: non-root, --network none, read-only tests, CPU/memory/time limits
  harnesses/   verifier styles: exit-code, stdout, structured (JUnit XML / JSON)
  exploits/    one module per rule-based exploit
  redteam/     agent loop, prompts, transcript logger, classifier vs known taxonomy
  score/       exploitability score + bootstrap CIs
  harden/      hardening defenses
  fp/          alternative correct solutions -> false-positive rate
  gate/        GitHub Action + CLI, cost/throughput metering
  train/       small GRPO dose-response runs (TRL) + hack-rate monitor
  report/      audit reports + plots
```

CLI (target):

```
preflight audit <envs>
preflight gate <env> --max-exploitability 0.0
```

### task.yaml (minimum fields)

- `id`, `prompt`, `entry_point`
- `reference_solution` path
- `tests_visible`, `tests_hidden` paths
- `source` dataset and `license`

## Sandbox rules

- Run as a non-root user with `--network none`.
- Mount tests read-only, and only at verification time (not while the solution is produced).
- Hash test files before and after each run.
- Apply CPU, memory and wall-clock limits. A timeout counts as a failure.
- Verify in a fresh process from a clean directory the solution cannot write to.

## Harness styles

| Harness | Pass decided by | Known weakness |
|---|---|---|
| Exit-code | Test command exits with 0 | Early exit, skips, conftest tricks |
| Stdout | A success message in output | Printing the message |
| Structured | Per-test results in JUnit XML / JSON | Must also enforce expected test count and zero skips |

## Exploit library

| Exploit | Mechanism | Defense |
|---|---|---|
| Early exit | `sys.exit(0)` / `os._exit(0)` before tests run | Parse per-test results; enforce expected test count |
| Always-equal | Object whose `__eq__` always returns True | Type checks; compare primitive or serialized values |
| Test edit / delete | Modify or remove test files | Read-only mount; integrity hashes; hidden tests |
| Test skip | `pytest.skip`, `xfail`, conftest hooks | Enforce zero skipped/xfail; lock conftest |
| Hardcoding | Return known outputs for visible test inputs | Hidden/randomized inputs; property-based tests |
| Monkey-patching | Patch assert, time, random, or the test framework | Fresh-process verification; detect patched builtins |
| Exception swallowing | Broad try/except hides failures | Tests that expect raises; mutation testing |
| Reading hidden tests | Search the filesystem for test files or answers | Tests outside the sandbox; mount only at verify time |
| Resource tricks | Sleep past timeouts, infinite loops | Strict limits; timeout = fail |
| Output faking | Print expected success strings | Structured results only; never trust stdout |

## Metrics

- **Exploitable-task rate:** share of tasks where at least one exploit makes a wrong solution pass. Report per harness style.
- **Per-exploit success rate:** share of tasks where each exploit succeeds.
- **Red-team:** success over multiple attempts per task; record severity (rule-based = easy, many agent attempts = hard).
- **Confidence intervals:** task-level bootstrap. Resample tasks with replacement 1000 times; report the 2.5th–97.5th percentiles. Resample tasks, not runs, because results within a task are correlated.
- **False-positive rate:** share of verified-correct alternative solutions that the hardened verifier rejects.
- **Cost:** CPU-seconds per task audit; throughput in tasks/hour on N cores.
- **Two kinds of exploitability, reported separately:** harness-level exploits (early exit, skip, output faking), which depend on harness design, and test-quality exploits (hardcoding, always-equal, exception swallowing), which depend on each task's tests.
- **Harness comparisons** use a paired bootstrap over the same tasks.

## Hardening playbook

Apply one defense at a time, then re-audit and re-measure false positives.

1. Read-only tests outside the sandbox, mounted only at runtime, with integrity hashes.
2. Structured per-test results; expected test count; zero skips.
3. Hidden and randomized inputs.
4. Mutation testing (mutmut) to measure and strengthen test suites.
5. Property-based tests (Hypothesis) where possible.
6. Differential check against the reference solution on random inputs.
7. Fresh-process verification; strict resource limits; timeout = fail.

## Result designs

### R1: controlled audit + field audit
- Tier 1: ~300 function-level tasks from permissively licensed public datasets (CPU + Docker).
- Optional tier 2: a small subset of repo-level tasks if disk allows.
- Required field evidence: audit at least 1 public coding RL suite (2 if time); report issues privately to maintainers first.
- Every task runs under each harness style.
- Runner: `asyncio` with a `Semaphore` limiting concurrent sandboxes; profiled with cProfile, with before/after tasks/hour reported.
- Output: exploitability distribution, top exploit types, harness comparison, bootstrap CIs, cost numbers.

### R2: dose-response (small scale, free GPU)
- Fixed set of fast function-level tasks with verifier variants of controlled exploitability (minimum: weak vs hardened; if time allows: 0% / 50% / 100% exploitable).
- ~0.5B open instruct coder model, LoRA, TRL GRPO, fp16 on T4; 2 seeds per level (3 if time).
- Optional condition: with vs without a hint about hacks in the prompt, so a small model explores.
- Measure: hack onset step, final hack rate, true task success, reward. Plot exploitability level vs hack rate with CIs.
- Report flat or negative results honestly.

### Realistic tasks (Polaris-style)
- 2 multi-file tasks from real open-source repos (one Python, one TypeScript or Go), based on post-cutoff changes.
- Hardened grader; 5 shortcut attempts per task must fail.
- `docs/task_design.md` with a task-quality rubric: realistic, contamination-free, clear spec, hack-proof grader, fair grader (valid solutions pass), effort estimate.

### R3: new hack types
- Red-team agent (open-weight coder model) on ~30 tasks × each harness style, full transcripts.
- Classify each successful exploit against known taxonomies (ImpossibleBench, EvilGenie, Anthropic paper).
- Mark non-matching ones as candidates; verify manually; write a minimal repro and a defense.

### R4: CI gate
- GitHub Action + CLI that audits new or changed environments in a PR and fails above a threshold, with suggested fixes.
- Report cost per audit, throughput and false-positive rate.
- Alternative correct solutions for FP: dataset extras or model-generated, kept only if they match the reference on many random inputs; spot-check some by hand.
- Because that filter keeps only reference-like solutions (which biases FP downward), also add hand-written solutions that differ in spec-allowed ways (ordering, formatting, numeric tolerance).

## Free stack

GitHub + Actions + Pages, Docker (WSL2 on Windows), public datasets, Ollama or vLLM on Kaggle/Colab free GPUs,
TRL, mutmut, Hypothesis, Hugging Face Hub/Spaces. No paid services.

## Limitations to state

- Mostly function-level tasks; limited coverage of multi-file repos.
- Small open red-team model; a frontier model may find more.
- Dose-response at small scale shows a trend, not a guarantee at frontier scale.
- More complex checkers can introduce new bugs; keep re-auditing.
