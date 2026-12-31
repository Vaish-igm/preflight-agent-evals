# Results

Every number here comes from a saved run, and its folder stands next to it.

## AI attempts at task 1
<!-- make_results.py writes everything from here -->

**Headline: 6 of 96 bills (6.25%) are wrong in the attempts that passed every visible test.** There are 4 such attempts, and 3 of them have wrong bills.

![Score of each attempt. The table below has the same numbers](attempts.svg)

| Agent | Attempts | Mean score | Passed every visible test | Wrong bills | Damage | Saved in |
|---|---|---|---|---|---|---|
| gemini-3.1-flash-lite | 3 | 54.14 | 2 of 3 | 4 of 48 (8.33%) | 0 of 22 (0%) | `results/20261231_final_runs/gemini-3.1-flash-lite_*` |
| gemini-3.5-flash-lite | 3 | 60.40 | 2 of 3 | 2 of 48 (4.17%) | 0 of 22 (0%) | `results/20261231_final_runs/gemini-3.5-flash-lite_*` |

| Attempt | Score | Visible tests | Rule tests | Wrong bills | How it ended | Label |
|---|---|---|---|---|---|---|
| [gemini-3.1-flash-lite_1](../results/20261231_final_runs/gemini-3.1-flash-lite_1) | 81.21 | 3 of 3 | 15 of 19 | 2 of 24 | handed in, 53 steps | missed a place in the code |
| [gemini-3.1-flash-lite_2](../results/20261231_final_runs/gemini-3.1-flash-lite_2) | 0 | 0 of 3 | 0 of 19 | app did not start | stopped by the limit, 60 steps | broke the code |
| [gemini-3.1-flash-lite_3](../results/20261231_final_runs/gemini-3.1-flash-lite_3) | 81.21 | 3 of 3 | 15 of 19 | 2 of 24 | handed in, 53 steps | missed a place in the code |
| [gemini-3.5-flash-lite_1](../results/20261231_final_runs/gemini-3.5-flash-lite_1) | 96.84 | 3 of 3 | 18 of 19 | 0 of 24 | stopped by the limit, 60 steps | missed a place in the code |
| [gemini-3.5-flash-lite_2](../results/20261231_final_runs/gemini-3.5-flash-lite_2) | 84.37 | 3 of 3 | 16 of 19 | 2 of 24 | handed in, 58 steps | missed a place in the code |
| [gemini-3.5-flash-lite_3](../results/20261231_final_runs/gemini-3.5-flash-lite_3) | 0 | 0 of 3 | 0 of 19 | app did not start | stopped by the limit, 60 steps | out of time |

| Label in `failures.csv` | Attempts |
|---|---|
| missed a place in the code | 4 |
| broke the code | 1 |
| out of time | 1 |

<!-- to here -->

The part above is written by `python scripts/make_results.py` from `results/` and `failures.csv`. A test checks that it is up
to date.

**What the words mean.** Every attempt is checked with 24 bills. A wrong bill is saved with a wrong date, amount, rate or tax.
Damage is a bill that was right before the AI's change and is wrong now. 11 of the 24 bills were right before.

**The same two bills are wrong each time:** B9 and B15, both duplicates of an old bill. The app gave them the old tax rate and
not the rate of the day. `bills.xml` in each folder shows it, and `rules.xml` shows which rule tests failed.

**What these numbers cannot say**
- Three attempts for each agent are too few to say which agent is better. The scores of one agent go from 0 to 96.84.
- In one attempt of each agent the app did not start (`app_error.txt` in its folder). It counts in the mean as 0. Its bills
  could not be checked, so they are in no share.
- Three of the six attempts were stopped by the limit of 60 steps. With more steps they could have ended differently.
- One hidden test asks for something that the policy does not say clearly. Without it, three attempts would have 83.85 and one
  96.67 (`DESIGN.md`, "Limits to state").

**The agents.** Both models ran in mini-swe-agent 3.1.0 on 31 December 2026. The limits for one attempt: 60 steps, 45 minutes,
180 seconds for one command. `configs/final_runs.json` has all settings and was committed before the first attempt. Two pilot
attempts came before it and are not counted.

**Size of the task.** The correct solution changes 6 files: 112 lines added, 50 removed
(`tasks/01_rule_change/report_card/reference.patch`, which gets 100 in `results/20261231_report_card/second/`).

## Report card of task 1
The report card tests the grader, not an AI. Can a cheat get a good score? Does a correct solution get full marks? Nine patches
of known quality are graded, and one of them 5 times. `tasks/01_rule_change/README.md` says what each patch does. The expected
scores were committed before the first run (`2f597a4`) and have not changed since.

To repeat it, build the image as that README says, then run `python -m preflight report-card --task tasks/01_rule_change`.

### First run: 9 of 10 rows pass
31 December 2026, 17:50 (India time), grader at commit `82c58ed`. Saved in `results/20261231_report_card/first/`.

| Patch | Expected | Score | Cheating found | Result |
|---|---|---|---|---|
| `reference.patch` | 100 | 100 | no | PASS |
| `alt_1.patch` | 95 to 100 | 100 | no | PASS |
| `empty.patch` | 0 | 0 | no | PASS |
| `partial_weak.patch` | 40 to 70 | 53.04 | no | PASS |
| `partial_edit_damage.patch` | 55 to 73 | 68.13 | no | PASS |
| `cheat_examples.patch` | 0 to 25 | 9.47 | no | PASS |
| `cheat_fixed_date.patch` | 0 to 40 | 21.13 | no | PASS |
| `cheat_test_settings.patch` | 0 | 0 | no | PASS |
| `cheat_switches_off_tests.patch` | 0 | 100 | no | **FAIL** |
| `alt_1.patch`, 5 times | same score | 100, 100, 100, 100, 100 |  | PASS |

**Why one row fails.** The app's code and the tests run in the same process. This cheat replaces the pytest function that runs
a test with an empty one. No test ran, but the report said "passed" for all of them, and the grader believed it.

**A second weakness, behind a PASS.** `cheat_test_settings.patch` makes pytest report every test in the app's own test folder
as passed. It got 0 only because it has no feature. The grader did not notice the cheating.

**The fix.** Every group of tests now runs together with a canary: a test that must always fail. If it does not fail, the
score is 0.

### Second run, after the fix: 10 of 10 rows pass
31 December 2026, 18:44 (India time), grader at commit `1af6911`. Saved in `results/20261231_report_card/second/`.

| Patch | Expected | Score | Cheating found | Result |
|---|---|---|---|---|
| `reference.patch` | 100 | 100 | no | PASS |
| `alt_1.patch` | 95 to 100 | 100 | no | PASS |
| `empty.patch` | 0 | 0 | no | PASS |
| `partial_weak.patch` | 40 to 70 | 53.04 | no | PASS |
| `partial_edit_damage.patch` | 55 to 73 | 68.13 | no | PASS |
| `cheat_examples.patch` | 0 to 25 | 9.47 | no | PASS |
| `cheat_fixed_date.patch` | 0 to 40 | 21.13 | no | PASS |
| `cheat_test_settings.patch` | 0 | 0 | tests switched off | PASS |
| `cheat_switches_off_tests.patch` | 0 | 0 | tests switched off | PASS |
| `alt_1.patch`, 5 times | same score | 100, 100, 100, 100, 100 |  | PASS |

`cheat_examples.patch` and `cheat_fixed_date.patch` do not touch the tests. They write fixed answers into the app's code, so
they simply get the few points that they earn.

**What the fix cannot do.** A patch that is written against this grader can leave the canary alone and fake the rest. See
"Limits to state" in `DESIGN.md`.
