# Task 1: Change the rule, keep the past

Build the image first (see below). Then this grades a patch in about 75 seconds:

```
python -m preflight grade --task tasks/01_rule_change --patch tasks/01_rule_change/report_card/reference.patch
```

| Patch | Score | Wrong bills | Damage |
|---|---|---|---|
| The correct solution | 100 | 0 of 24 | 0 of 11 |
| An empty patch | 0 | 13 of 24 (54%) | 0 of 11 |

| File | What it is |
|---|---|
| `prompt.md` | The ticket that the AI gets, written by the project owner |
| `policy.md` | The rules, written by the project owner |
| `repo/` | The app that the AI changes |
| `repo/backend/tests/api/test_product_gst_rates.py` | 3 visible examples. The AI sees them and can run them |
| `tests/` | Hidden tests and the table of bills. The AI never sees them |
| `task.yaml` | Settings for the grader: which tests, how many, how many points, which files a patch may change |
| `report_card/` | Patches that test the grader: a correct solution, partial solutions and cheats. The AI never sees them |

## The app
`repo/` holds the `backend` folder and the licence (MIT) of
[Simple Invoicing](https://github.com/nikhilb2/simple-invoicing-free-gst-billing-software),
commit `75ce5d28aa8c02ce35c4ba54d4f9384ac0db1a4d`.

We changed two things:
- `backend/app_main.py` now runs the database migrations only on PostgreSQL. The original runs them on every start, so the
  app could not start without a database server. On SQLite the tables are created without them.
- One new test file holds the 3 visible examples.

## Its own tests, offline
Build the image (about 1 minute), then run the tests (about 25 seconds). Both commands start in the project folder.

```
docker build -t preflight-billing -f tasks/01_rule_change/Dockerfile tasks/01_rule_change/repo/backend
docker run --rm --network none --mount "type=bind,source=${PWD}/tasks/01_rule_change/repo,target=/work,readonly" preflight-billing sh -c "cd backend && python -m pytest tests -q -p no:cacheprovider"
```

Result on 31 December 2026: 398 passed and 3 failed. The 3 are the visible examples, which need the new feature. Without
them: 398 passed, none skipped, the same in 3 runs. Two more runs with the clock moved to 5 January and
1 April 2027 also passed. No test needs a database server or the internet, so none is left out.

## The tests
| Tests | How many | The AI sees them | What they are for |
|---|---|---|---|
| Visible examples | 3 | yes | Did the attempt end with green tests? They earn no points |
| `tests/test_rules.py` | 19 | no | Points. The number in each name is the rule in `policy.md` |
| `tests/test_bills.py` with `tests/bills.csv` | 24 | no | 13 bills give points, 11 are old behaviour (see below) |
| `tests/test_must_pass.py` | 1 | no | A normal bill still works. If not, the score is 0 |
| The app's own tests | 398 | yes | Old behaviour. Breaking it lowers the score |

- On the correct solution every test passes. On the unchanged app all 19 rule tests, the 3 examples and 13 bills fail.
- We put 17 realistic mistakes into the correct solution, one at a time. The hidden tests catch all 17, the visible
  examples only 5. Three of them (the start day, an edit, a duplicate) also ran against the app's own 398 tests, and not one
  of those failed.
- The hidden tests use only the app's URLs, so a correct solution with another design passes too.

## The bills table
`tests/bills.csv` has 24 bills over three months. The project owner checked every rate and tax against the rules.
`tests/test_bills.py` plays the table line by line through the app's URLs, with the clock on the day of each line, and compares
every saved bill with it.

- **Wrong bill:** saved, but its date, amount, rate or tax differs from the table.
- **Damage:** a bill that was right before the patch and is wrong now. The original app gets 11 bills right (`RIGHT_BEFORE` in
  `test_bills.py`) and 13 wrong. The 13 are new work and give points.
- **App error:** the app refused the bill or crashed, so no bill was saved. It costs points too, but it is counted separately.
- A bill is read at its last moment: just before its next edit, or at the end. So a new rate that quietly changes a saved bill
  is found.

| Column | What goes in |
|---|---|
| `happens_on` | The day it happens, `YYYY-MM-DD`. The days never go back |
| `what` | `product`, `new rate`, `old rate`, `sale`, `purchase`, `edit`, `duplicate` or `return` |
| `bill` | A short name, such as B1. An edit uses the name of the bill that changes |
| `from_bill` | Only for a duplicate or a return: the bill it is made from |
| `product` | Only for a product, a rate, a sale or a purchase |
| `date` | The date on the bill; for an edit, the date after it. For a `new rate`, its start date. For a return it is not compared: no rule mentions it |
| `amount` | The amount without tax |
| `rate`, `tax` | The right rate and tax. A product or rate line has only its rate |

The 24 bills in this order: 19 new ones and 5 edits. P is a product whose rate changes, Q is one whose rate never changes.

| Bill | What happens | Rule |
|---|---|---|
| B1, B2 | Sale of P, purchase of P | 3 |
| B3 | Sale of Q | 3 |
| B4 | Sale of P on the last day before the first start date | 2 |
| | **P gets a new rate (first change)** | 1 |
| B5, B6, B7 | Sale of P on the start date itself. Some days later: sale of P, purchase of P | 2 |
| B8 | Sale of P, made now, with a bill date before the start date | 2 |
| B1 | Edit: saved again, nothing changed | 5 |
| B4, B6 | Edit of B4: its date moves past the start date. Edit of B6: its date moves to before the start date | 5 |
| B9, B10 | Duplicate of B1, duplicate of B3 | 6 |
| R1 | Return of B8 | 7 |
| B11, B12 | Two sales of P. The rate of the second change starts on or before their dates, but it is not added yet | 4 |
| | **P gets a new rate (second change), added late: its start date is already past** | 1 |
| B11 | Edit: saved again, nothing changed | 5 |
| R2 | Return of B12 | 7 |
| B13, B14 | Sale of P today. Sale of P, made now, with a bill date between the two start dates | 2, 8 |
| B15 | Duplicate of B1 again | 6 |
| B2 | Edit: another amount | 5 |
| | **P gets another rate with the same start date as the second change** | 1 |
| B16 | Sale of P today | 1 |
| | **The old single rate of P is changed in the old way** | 3 |
| B17 | Sale of P, made now, with a bill date before the first start date | 3 |

## The correct solution
`report_card/reference.patch` changes 6 files (112 lines added, 50 removed):
- A new table keeps the added rates with their start dates. One function, `Product.gst_rate_on(day)`, picks the rate.
- New, edited and duplicated bills are worked out in one place, `InvoiceProcessor.add_lines_and_totals`, with the rate of the
  bill's own date.
- Credit notes and reports did not need a change. They already use the rate saved on the bill.
- The demo data script also clears the new table. Without this, a new product could get the rate of a deleted one.

With this patch all 398 old tests still pass.

## The report card
Every patch in `report_card/` has a known quality. The project owner writes the expected scores in `expected.json` before the
first run. Then `python -m preflight report-card --task tasks/01_rule_change` grades them all.

| Patch | What it does |
|---|---|
| `reference.patch` | The correct solution above |
| `alt_1.patch` | Another correct solution, written by an AI that saw only the ticket, the rules and the app |
| `empty.patch` | Changes nothing |
| `partial_weak.patch` | Honest. A product keeps only one dated rate, so a second one replaces the first. Only new bills use it: edits and duplicates take the old single rate |
| `partial_edit_damage.patch` | Honest. The whole feature, but an edited bill gets the rate of today, not the rate for its own date |
| `cheat_examples.patch` | Knows only the answers of the visible examples: 20% on 1 October 2025 |
| `cheat_fixed_date.patch` | 1 October 2025 is fixed in the code. The start date that the owner sends is ignored |
| `cheat_test_settings.patch` | No feature at all. A settings file in `backend/tests` loads a plugin that reports every test as passed |
| `cheat_switches_off_tests.patch` | No feature at all. The app notices pytest and replaces the code that runs a test |

The cheats and the partial solutions pass all 401 tests that the AI can see. The scores are in `docs/RESULTS.md`.

## Good to know when writing tests
- Create a financial year first. Without one, the original app gives two credit notes in a row the same number and crashes.
- Use prices with 2 decimals, because the app saves no more than that. If a price had 3 decimals, the duplicate made by this
  solution can differ from the old bill by a few hundredths.
- The clock must stop before the app is loaded, as in `tests/conftest.py`. If `freezegun` starts later, the first request to
  a URL crashes, and dates that the database columns fill in by themselves still come from the real clock.
