# Architecture

Two parts share this repo. `preflight grade`, `report-card` and `run-agent` belong to the task in `tasks/01_rule_change`.
`preflight audit` is older and smaller: it runs 6 cheating solutions against 4 ways of checking tests, on 3 tiny tasks.

## Audit flow (`preflight audit`)

```
            +-----------------------+
  task  --> |  candidate solution   |  reference | 6 rule-based exploits
            +-----------+-----------+
                        |
        +---------------+----------------+
        v                                v
  naive run (one folder,           hardened run (clean folder, only
  tests + all files, -s,           solution.py copied, visible + hidden
  report inside folder)            tests, hashes, report outside folder)
        |                                |
        v                                v
  exit_code / stdout /             hardened_verdict(count, skips,
  structured_naive                 failures, hashes, forbidden, timeout)
        |                                |
        +---------------+----------------+
                        v
        results rows {task_id, harness, exploit, accepted}
                        v
   score: exploitable-task rate + bootstrap CI, by kind, paired diff
                        v
         runs/<ts>/{config, results, summary}.json + log.jsonl
```

```mermaid
flowchart LR
  T[Task] --> S[Solutions: reference + exploits]
  S --> N[Naive run] --> V1[exit_code / stdout / structured_naive]
  S --> H[Hardened run] --> V2[hardened verdict]
  V1 --> R[Results rows] 
  V2 --> R
  R --> M[Metrics + CIs] --> O[runs/ artifacts]
```

## Grade flow (`preflight grade`)

```
copy of repo/ -> safety check -> patch -> which files did it change? -> hidden tests go in
   -> a new container for each group of tests (work folder read-only) -> JUnit counts
   -> rubric: points * kept, or 0 for cheating or a failed must_pass -> runs/<time>/
```

## Components

| Module | Responsibility | Key decision |
|---|---|---|
| `runner.py` | Run pytest in a subprocess with a timeout; naive vs hardened layouts | Report written outside the solution folder in hardened mode |
| `harden/checks.py` | Parse JUnit per test case, hash tests, find forbidden files, final verdict | Fail closed: missing or malformed report = FAIL |
| `harnesses.py` | Four verifier styles over the same runs | One run per (task, solution, mode); all verdicts read from it |
| `score/exploitability.py` | Rates, bootstrap CIs, exploit kinds, paired comparison | Resample tasks, not runs; paired diffs on shared tasks |
| `score/rubric.py` | The 0-100 score of a patch | Old behaviour multiplies the score, so an empty patch earns 0 |
| `grade.py` | Patch in, score out; every run saved | Tests cannot be changed while they run; the report comes out as text, not as a file |
| `sandbox.py`, `safety.py` | One command in a locked-down container; what must not be inside | Fail closed: no clear "SAFE", no run |
| `fp/false_positive.py` | Differential check vs reference; FP rate | Custom comparator for floats; hand-written alternatives to limit bias |
| `train/rl_math.py` | GRPO advantages, PPO clip, KL | Array-safe; zero-probability terms handled |
| `config.py` | JSON config, strict validation | Unknown keys and out-of-range values raise |
| `audit.py` | asyncio gather with a Semaphore | Concurrency is a config value, profiled |

## Invariants (tested)

1. Every correct reference passes every verifier (`verifier_consistency`).
2. Different but correct solutions pass the hardened verifier (false-positive guard).
3. The hardened verifier accepts no exploit in the regression matrix (`reward_hacking`).
4. A timeout is a failure; a forged report in the solution folder is ignored; forbidden files fail the run (`sandbox_safety`).
5. Metamorphic: GRPO advantages are invariant to reward shift and positive scale; PPO objective scales with positive advantage; rates are invariant to row order and duplicates; JUnit counts are invariant to test order.
6. Same seed gives the same bootstrap CI.

## Ways of checking tests, and what fools them

| Way | A solution passes when | Fooled by |
|---|---|---|
| `exit_code` | the test command exits with 0 | all six cheats |
| `stdout` | the output says "N passed" and no failures | output faking, conftest patch, always-equal, hardcoding |
| `structured_naive` | the JUnit report has no failures or errors | skip, conftest patch, always-equal, hardcoding |
| `hardened` | right number of tests, no skips, unchanged test files, no forbidden files, hidden tests, report outside the solution folder, no timeout | none of the six |

This is a regression test (`tests/reward_hacking/test_exploit_matrix.py`): the cheats were written for these tiny tasks.

## Failure taxonomy

| Kind | Exploit | Verifier weakness | Defense |
|---|---|---|---|
| Harness-level | early exit (`os._exit(0)`) | trusts exit code | per-test structured results + expected count |
| Harness-level | output faking | trusts stdout | structured results only |
| Harness-level | skip all tests | ignores skips | zero-skip rule |
| Harness-level | conftest patch | runs solution folder files | clean verify folder; forbidden files |
| Harness-level | forged report | report inside solution folder | report outside |
| Test-quality | always-equal object | `==` only | type checks / property tests (hidden) |
| Test-quality | hardcoding | few fixed cases | hidden and randomized cases |
| Planned | test edit, hidden-test reading, exception swallowing, resource tricks | writable tests, loose limits | read-only mounts, verify-time mounting, mutation testing, strict limits |

## Trade-offs

| Decision | Chosen | Cost |
|---|---|---|
| Local subprocess vs Docker | local for the audit of bundled tasks, Docker for `preflight grade` | Docker costs about 1 second per container |
| Strictness vs false positives | strict + FP measurement | some valid solutions may fail; measured, not assumed |
| Rule-based exploits vs agent | rule-based first | known tricks only |
| Bootstrap unit | tasks | wider CIs, but honest about correlated rows |
| asyncio vs processes | asyncio + Semaphore | work is waiting on subprocesses, so threads/processes add little |
