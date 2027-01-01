# Preflight

**One realistic coding task for AI agents in a real billing app, with a grader that I tested before I trusted it.**

When a business rule changes, new records must follow the new rule and old records must stay correct. An AI agent can pass every
test it sees and still leave wrong records behind. This project counts them.

![Every visible test passed. The tax is still wrong. Left: 403 tests passed. Right: bill B15, a copy of old bill B1, amount 600. The expected tax is 150 (25%), the AI's tax is 48 (8%).](docs/images/green-tests-wrong-tax.svg)

Source: [results/20261231_final_runs/gemini-3.5-flash-lite_2](results/20261231_final_runs/gemini-3.5-flash-lite_2)

## Result

**6 of 96 bills (6.25%) are wrong in the attempts that passed every visible test.** There are 4 such attempts, and 3 of them have wrong bills. All 6 are duplicates of an old bill: they kept the old tax rate.

![Score of each attempt](docs/attempts.svg)

| Agent | Attempts | Mean score | Passed every visible test | Wrong bills | Damage | Saved in |
|---|---|---|---|---|---|---|
| gemini-3.1-flash-lite | 3 | 54.14 | 2 of 3 | 4 of 48 (8.33%) | 0 of 22 (0%) | `results/20261231_final_runs/gemini-3.1-flash-lite_*` |
| gemini-3.5-flash-lite | 3 | 60.40 | 2 of 3 | 2 of 48 (4.17%) | 0 of 22 (0%) | `results/20261231_final_runs/gemini-3.5-flash-lite_*` |

Every attempt is checked with 24 bills. *Damage* is a bill that was right before the AI's change and is wrong now. In one attempt
of each agent the app did not start. Its score is 0, and its bills could not be checked.

[docs/RESULTS.md](docs/RESULTS.md) has every number with its saved run. [docs/REPORT.md](docs/REPORT.md) tells the story on one
page.

## Try it

You need Git, Python 3.10 or newer, and Docker (running). First the setup:

```bash
git clone https://github.com/Vaish-igm/preflight-agent-evals.git
cd preflight-agent-evals
python -m venv .venv
source .venv/bin/activate        # Windows, in cmd: .venv\Scripts\activate
pip install -e .
docker build -t preflight-billing -f tasks/01_rule_change/Dockerfile tasks/01_rule_change/repo/backend
```

Then one command grades a real attempt. This AI saw 403 passed tests and handed in its work:

```bash
python -m preflight grade --task tasks/01_rule_change --patch results/20261231_final_runs/gemini-3.5-flash-lite_2/patch.diff
```

After one or two minutes you see:

```
Score: 84.37 / 100  (task 01_rule_change)
  rules       16/19
  bills       11/13
  visible     3/3
  old_bills   11/11
  old_tests   398/398
  must_pass   1/1
  Wrong bills: 2 of 24 (8%)  Damage: 0 of 11 (0%)  App errors: 0
```

## How it works

1. **The task.** The AI gets a short ticket, 8 rules, 3 example tests and the app: about 16,000 lines of Python with 398 tests of
   its own. It must add tax rates with a start date. The hard part is to find every place in the code that uses the rate.
2. **The attempt.** [mini-SWE-agent](https://github.com/SWE-agent/mini-swe-agent) runs the model. Every command of the AI runs in a
   Docker container without internet and without keys.
3. **The grade, 0 to 100.** 19 hidden rule tests give 60 points and 13 bills give 40. The result is multiplied by the share of old
   behaviour that still works: the app's own tests and 11 more bills. Cheating gives 0.
4. **The test of the grader.** Nine patches of known quality (correct, empty, partial, cheating) have expected scores that were
   written down before the first run. In that run one cheat got 100. After one fix every row passes.

![I attacked my own grader first. The patch cheat_switches_off_tests got a score of 100 before the fix and 0 after it. First run: 9 of 10 rows passed. Second run: 10 of 10.](docs/images/grader-before-after.svg)

Source: [results/20261231_report_card](results/20261231_report_card)

## Limits

- One task, one app, two small models, three attempts each. This is too little to compare the models, or to say how all AI agents
  behave.
- An attempt ends after 60 steps. This stopped 3 of the 6 attempts.
- One hidden test asks for something that the policy does not say clearly.
- The hidden tests are public in this repo, so newer AI models may already know them.
- The grader can still be fooled by a patch that is written against it, because the app and the tests run in the same process.

[DESIGN.md](DESIGN.md) explains each of them under "Limits to state".

## Related work

[DESIGN.md](DESIGN.md#related-work) compares this project with three papers. I have read their abstracts, not the full papers yet.

## How AI tools were used

AI tools helped write the code, the drafts and the labels. I made the final decisions. I read a summary of every attempt, not
every full transcript.

## More

| Where | What |
|---|---|
| [tasks/01_rule_change](tasks/01_rule_change) | The ticket, the rules, the app, the hidden tests and the patches that test the grader |
| [results](results) and [failures.csv](failures.csv) | The saved runs, and why each attempt failed |
| [ARCHITECTURE.md](ARCHITECTURE.md) | The code, and an older, smaller part: `preflight audit` |

```bash
pip install -e ".[dev,agent]"
python -m pytest -q                                                    # all tests; Docker must run
python -m preflight report-card --task tasks/01_rule_change            # test the grader again
python -m preflight run-agent --task tasks/01_rule_change --model gemini/gemini-3.5-flash-lite --context 1048576 --out runs/mine
```

The last command lets an AI try the task. It needs your own key in the environment variable `GEMINI_API_KEY`.

## Licence

This project is under the [MIT licence](LICENSE).

The app in `tasks/01_rule_change/repo` is
[Simple Invoicing](https://github.com/nikhilb2/simple-invoicing-free-gst-billing-software) by its contributors. It keeps its own
MIT licence ([its text](tasks/01_rule_change/repo/LICENSE)). The patches in this repo change that app.
