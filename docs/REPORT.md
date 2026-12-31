# When the rule changes, do old records stay right?

One page, 31 December 2026. Every number comes from a saved run: see [RESULTS.md](RESULTS.md).

## Problem
When a business rule changes, new records must follow the new rule and old records must stay correct. An AI can pass every test
and still miss a place.

The original app shows how easily this goes wrong. A product's tax rate changed from 5% to 18%. Then only the note on an old
bill was edited, and the tax of that bill went from 50 to 180 (`results/20261231_rate_today/`).

## Task
The app is Simple Invoicing, a real open-source billing app. The AI had to add tax rates with a start date. The hard part is
that a new bill, an edited bill, a duplicate and a return each need a different check:

| Bill | The right tax rate |
|---|---|
| New | The rate for the date on the bill |
| Edited | The rate for the bill's own date, not for today |
| Duplicate | Today's rate |
| Return | The rate saved on the old bill |

## Checker
Hidden rule tests give 60 points, and 13 bills that need the new feature give 40. The result is multiplied by the share of old
behaviour that still works.

Before testing any AI, I tested the checker with correct, partial and cheating solutions. One cheat only switched the tests off
and got 100. I fixed that and kept the cheat as a test.

## Result
Two small Gemini models made 3 attempts each. Two attempts broke the app, so it did not start. The other four passed every
visible test, but 3 of those 4 had wrong tax: 6 of 96 bills (6.25%), all of them duplicates. No old bill was damaged in those
four.

![Score of each attempt](attempts.svg)

## One failure
Gemini 3.5 Flash Lite wrote that its change "automatically satisfies Rule 6", the rule for duplicates. It never opened that
code. Later it planned a test for duplicates but did not write it. It saw 403 tests pass and handed in its work. Two duplicated
bills kept the old rate. ([Transcript](../results/20261231_final_runs/gemini-3.5-flash-lite_2/transcript.json), steps 19, 55,
56 and 58.)

## Limits
One task, one app, two small models, six attempts, and at most 60 steps for each. One hidden test was not clear in the policy.
This does not show how all AI agents behave. `DESIGN.md` has the full list under "Limits to state".

## How AI tools were used
AI tools helped write the code, the drafts and the labels. I made the final decisions. I read a summary of every attempt, not
every full transcript.
