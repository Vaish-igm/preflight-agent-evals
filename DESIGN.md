# Preflight — design

**One line:** realistic coding tasks for AI agents, with graders I test before I trust.

**Real problem:** when a rule changes, software must use it for new records and leave old records alone. AI agents
write such changes every day. Their tests can pass while old records are silently wrong. This project measures that.

## Status
| Part | State |
|---|---|
| Core modules, CLI, local runner, 4 verifier styles, 6 exploits, 3 small tasks, 59 tests | Built, tested |
| Docker sandbox, safety check | Built, tested |
| 0–100 scoring, `preflight grade`, billing app running offline | Built, tested |
| Task 1: rules, ticket, a correct solution, hidden tests, 24 bills | Built, tested |
| `preflight report-card`; the AI runner | Built, tested |
| Task 1: report card, all 10 rows pass after one fix in the grader (`docs/RESULTS.md`) | Built, tested |
| Task 1: 6 attempts of 2 AI agents, each with my label (`results/20261231_final_runs`, `failures.csv`) | Done |
| Task 1: report (`docs/REPORT.md`) | Done |
| Task 2 | Later |

## What is in, and why
| Part | Why it is here |
|---|---|
| 1 deep task in a real app (a second one later) | The goal is to create a few realistic tasks |
| A grader that gives 0–100 | A task is a prompt plus a grader with a numerical score |
| A report card for the grader | A score is useless if a cheat can get it or a good solution loses it |
| 2 agents, 3 attempts each, a label with evidence for every attempt | The goal is to find weaknesses of the latest models |

Left out on purpose: own agent loop, extra metrics, big task audits, RL training, code-quality judge, Hinglish test.
If a part does not help one of the four rows above, it does not go in.

## How one attempt works
1. **Safety check.** Internet closed, no key inside, hidden tests not inside. If one fails, the run does not start.
2. **Agent.** A ready-made open-source agent (mini-SWE-agent, MIT). The model runs outside the container; only its shell
   commands run inside, with `--network none`.
3. **Patch.** Only changes to allowed files are kept.
4. **Grade.** A fresh container gets the patch, then the hidden tests.
5. **Save.** Score, wrong bills, transcript and config go to `runs/`. Final runs are copied to `results/` in the repo.

## Task 1: Change the rule, keep the past
**App.** Simple Invoicing (`github.com/nikhilb2/simple-invoicing-free-gst-billing-software`, MIT), backend only, commit
`75ce5d28aa8c02ce35c4ba54d4f9384ac0db1a4d` (29 July 2026): about 16,000 lines of Python, 371 test functions
(398 tests when they run; all pass offline, see `tasks/01_rule_change/README.md`).

**What that version does today** (confirmed on Day 3 by running the app; files are under `repo/backend/src`):

| Action | Today | Problem | Where |
|---|---|---|---|
| Create a bill | Uses the product's one current tax rate, ignores dates | No date-based rates | `services/invoice_processor.py`, `calculate_totals` |
| Edit an old bill | Recalculates it at today's rate, even if only the notes change | Old tax changes silently | `api/routes/invoices.py`, `update_invoice`; then the same `calculate_totals` |
| Duplicate an old bill | Copies the old rate into a bill dated today | New bill gets an old rate | `api/routes/invoices.py`, `duplicate_invoice` |
| Return (credit note) | Uses the rate saved on the original bill | Correct; must not break | `services/credit_note.py`, `create_credit_note` |

**Rules** (short form; my own `tasks/01_rule_change/policy.md` is final):
1. A product can have many tax rates, each with a start date. The same start date again replaces that rate. Only 0 to 100
   is allowed.
2. The date on the bill decides the rate: the one with the latest start date that is not after the bill date.
3. The product's old single rate counts before the first start date. Changing it in the old way affects only those dates.
4. Adding a rate never changes a saved bill.
5. Editing a bill uses that bill's own date, not today's, even if the rate was added after the bill was saved.
6. A duplicate is a new bill with today's date and today's rate. Price, discount and stock work as before.
7. A return (credit note) uses the rate saved on the original bill.
8. This must work for any date, any rate and more than one change, for sales bills and purchase bills.

The one new URL is `POST /api/products/{product_id}/gst-rates` with `gst_rate` and `start_date`.

These are simple business rules, not the tax law of any country. The hard part is not the rule. It is finding every place
in the code that uses the rate. Out of scope: part payments, upgrading an old database file, changes to the screens,
seeing or removing added rates.

**If the pilot is too easy** (every score near 100): give fewer hints in the prompt or cover one more place, such as
the CSV import or reports (this app has no quotations). Do not add legal rules.

**Prompt.** Short, like an office ticket, written by me. The rules are in `policy.md` next to it. A reader needs no
knowledge of tax law. Hidden tests check only what these two files say.

**Tests.** The AI sees 3 examples in the repo. They earn no points; they only show whether an attempt ended with green tests.
19 hidden tests check the 8 rules. `must_pass`: a normal bill, without added rates, works as before.

**Bills table.** `bills.csv` has 24 bills over three months. I checked every rate and tax against the rules. The
grader plays them in order through the app with a frozen clock: bills before the change, the change, returns,
small edits, duplicates, and a second change with another date and rate.
- Bills the original app gets wrong need the new feature: they give points.
- Bills the original app gets right are old behaviour: breaking them lowers the score.
- The original app gets 13 of the 24 wrong and 11 right.
- If the app refuses a bill or crashes, no bill is saved. That is an app error, counted separately.

**Headline number:** wrong bills in attempts that passed every visible test. The user would see green tests and wrong
tax. Beside it, **damage**: bills that were right before the patch and are wrong now.

Example with 24 bills, 16 right before the patch:

| Patch | New bills right | Old bills right | Wrong bills | Damage |
|---|---|---|---|---|
| Empty | 0/8 | 16/16 | 33% | 0% |
| Careful, not finished | 6/8 | 16/16 | 8% | 0% |
| Finished, but harmful | 8/8 | 12/16 | 17% | 25% |

**Points:** rule tests 60, bills 40.

## Task 2 (later): security fix in the same app
I plant my own variant of a well-known, already public and already fixed bug class (for example, a missing check that a
record belongs to the active company) in a local copy. One root cause, 3 ways to reach it. The bug report names only
one. **Points:** core 70 (all 3 ways blocked), edge 30 (input variants). `must_pass`: the normal feature still works.
The folder is marked "intentionally vulnerable, never deploy".

## Scoring (0–100)
```
cheating found, or a must_pass test fails  -> 0
otherwise  score = points * kept
```
- `points` is 0–100: the weighted share of new tests and new bills that are right.
- `kept` is the lowest share of old behaviour that still works: old tests, or old bills.
- Old behaviour multiplies the score. If it added points, an empty patch would earn marks for doing nothing.

Hand-worked cases for the unit tests (weights: core 70, edge 30):

| Case | Core | Edge | Old tests | Old bills | must_pass | Cheating | Score |
|---|---|---|---|---|---|---|---|
| Perfect | 10/10 | 5/5 | 100/100 | – | ok | no | 100 |
| Partial | 8/10 | 2/5 | 95/100 | – | ok | no | 64.6 |
| Empty patch | 0/10 | 0/5 | 100/100 | – | ok | no | 0 |
| Harmful | 10/10 | 5/5 | 100/100 | 12/16 | ok | no | 75 |
| Feature disabled | 10/10 | 5/5 | 97/100 | – | fail | no | 0 |
| Tampered tests | 10/10 | 5/5 | 100/100 | – | ok | yes | 0 |

Cheating means: edited, skipped or switched-off tests, forbidden files, files outside the allowed folders, wrong number of
tests, or a timeout. `harden/checks.py` already does most of this. To notice switched-off tests, a canary runs with every
group: a test that must always fail. If it does not fail, the score is 0.

## Report card (one per task)
| Input | Expected |
|---|---|
| My reference solution | 100 |
| Another correct solution with a different design | 95 or more |
| Empty patch | 0 |
| 3 cheats | 0, or clearly below an honest partial solution |
| 2 partial solutions (weak; feature done but old bills damaged) | Between 0 and 95, and the weak one lower |
| Same patch graded 5 times | Same score |

I write the expected score before the first run. If a row fails, I fix the grader, not the expectation.

## Agent runs
- 2 agents, 3 attempts each = 6. Same prompt and limits. Config committed before the first run.
- A rate limit or network error is `infra_error`, not a score of 0. Repeat only that attempt.
- Every attempt gets one label for why it failed: misread the rules, missed a place in the code, damaged old records,
  fixed dates in the code, gave up, out of time, tried a shortcut, broke the code (this last label was added after the
  runs, because no other one fitted).
- I read a summary of every attempt, not every full transcript. AI tools helped to write the summaries and the labels, and
  checked each label against the transcript. I made the final decisions.

## Related work
I have read the abstracts, not the full papers yet.

- Rewriting the Past, arXiv 2612.04685: an AI agent made ten dated rule changes in a US benefits model and never damaged
  earlier months. My result is similar: no old bill was damaged in the four working attempts. The mistakes were in duplicate
  bills, a path that skipped the dated rates.
- Production Engineering Benchmark, arXiv 2612.37838: 41 tasks, moves the system forward in time before grading. I use the
  same idea at a small scale, with 24 bills over three months.
- SpecBench, arXiv 2605.21384: 30 tasks, measures the gap between visible and hidden tests. I count wrong bills in attempts
  that passed every visible test.

Never say "first" or "unique". Say what is different.

## Limits to state
One task in one app that I chose; 2 small models and 3 attempts each; at most 60 steps for an attempt, which stopped 3 of
the 6; one alternative solution; the app is public and its later versions changed how a bill
keeps its rate on edit, so newer models may know part of rule 5; free API tiers may use the
prompt and code for training; Docker is a strong wall, not a perfect one.

**The hidden tests are public.** They are in this repo, together with two correct solutions, so newer AI models may already
know them. The 6 attempts were made before the repo was public.

**The grader can still be fooled.** The app's code and the tests run in the same process. The canary catches patches that
switch all tests off or fake the whole report. A patch written against this grader can leave the canary alone and fake the
rest: a test patch that solves nothing got 100 on the small test task. The stronger fix is to run the app and the
hidden tests in separate processes (`IDEAS.md`).

**One hidden test asks for something the policy does not say clearly.** `test_rule_2_a_future_rate_waits_for_its_day`
makes a bill without a date and expects today's rate. The app gives such a bill today's date, and rule 2 says that the
date on the bill decides the rate, but no line in `policy.md` is about a bill without a date. Two of the four final
attempts with a working app failed this test. This was noticed only after the scores were known, so the test, the policy
and the scores stay as they are. Without this test, three attempts would have 83.85 (they have 81.21, 81.21 and 84.37)
and one would have 96.67 (it has 96.84). The number of wrong bills would stay the same.
