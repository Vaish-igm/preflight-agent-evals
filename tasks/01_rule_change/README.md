# Task 1: Change the rule, keep the past

Not ready yet: `tests/bills.csv`, the script that plays it and `task.yaml` are still to come (see `PLAN.md`).

| File | What it is |
|---|---|
| `prompt.md` | The ticket that the AI gets, written by the project owner |
| `policy.md` | The rules, written by the project owner |
| `repo/` | The app that the AI changes |
| `repo/backend/tests/api/test_product_gst_rates.py` | 3 visible examples. The AI sees them and can run them |
| `tests/` | Hidden tests. The AI never sees them |
| `report_card/reference.patch` | A correct solution. The AI never sees it |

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
| `tests/test_must_pass.py` | 1 | no | A normal bill still works. If not, the score is 0 |
| The app's own tests | 398 | yes | Old behaviour. Breaking it lowers the score |

- On the correct solution every test passes. On the unchanged app all 19 rule tests and the 3 examples fail.
- We put 17 realistic mistakes into the correct solution, one at a time. The hidden tests catch all 17, the visible
  examples only 5. Three of them (the start day, an edit, a duplicate) also ran against the app's own 398 tests, and not one
  of those failed.
- The hidden tests use only the app's URLs, so a correct solution with another design passes too.

## The bills table
The project owner fills `tests/bills.csv` by hand. A script will play it line by line through the app's URLs, with the clock on
the day of each line, and compare every saved bill with the table. The first two lines are always these:

```
# PREFLIGHT-HIDDEN-TEST
happens_on,what,bill,from_bill,product,date,amount,rate,tax
```

| Column | What goes in |
|---|---|
| `happens_on` | The day it happens, `YYYY-MM-DD`. The days never go back |
| `what` | `product`, `new rate`, `old rate`, `sale`, `purchase`, `edit`, `duplicate` or `return` |
| `bill` | A short name, such as B1. An edit uses the name of the bill that changes |
| `from_bill` | Only for a duplicate or a return: the bill it is made from |
| `product` | Only for a product, a rate, a sale or a purchase |
| `date` | The date on the bill; for an edit, the date after it. For a `new rate`, its start date. Empty for a return |
| `amount` | The amount without tax |
| `rate`, `tax` | The right rate and tax, worked out by hand. A product or rate line has only its rate |

The 24 bills to cover, in this order. P is a product whose rate changes, Q is one whose rate never changes.

| No. | Bill | Rule |
|---|---|---|
| 1, 2 | Sale of P, purchase of P | 3 |
| 3 | Sale of Q | 3 |
| 4 | Sale of P on the last day before the first start date | 2 |
| | **P gets a new rate (first change)** | 1 |
| 5, 6, 7 | On the start date itself: sale of P. Some days later: sale of P, purchase of P | 2 |
| 8 | Sale of P, made now, with a bill date before the start date | 2 |
| 9 | Edit of bill 1: saved again, nothing changed | 5 |
| 10, 11 | Edit of bill 4: its date moves past the start date. Edit of bill 6: its date moves to before the start date | 5 |
| 12, 13 | Duplicate of bill 1, duplicate of bill 3 | 6 |
| 14 | Return of bill 8 | 7 |
| 15, 16 | Two sales of P. The rate of the second change will start on or before their dates, but it is not added yet | 4 |
| | **P gets a new rate (second change), added late: its start date is already past** | 1 |
| 17 | Edit of bill 15: saved again, nothing changed | 5 |
| 18 | Return of bill 16 | 7 |
| 19, 20 | Sale of P today. Sale of P, made now, with a bill date between the two start dates | 2, 8 |
| 21 | Duplicate of bill 1 again | 6 |
| 22 | Edit of bill 2: another amount | 5 |
| | **P gets another rate with the same start date as the second change** | 1 |
| 23 | Sale of P today | 1 |
| | **The old single rate of P is changed in the old way** | 3 |
| 24 | Sale of P, made now, with a bill date before the first start date | 3 |

## The correct solution
`report_card/reference.patch` changes 6 files (112 lines added, 50 removed):
- A new table keeps the added rates with their start dates. One function, `Product.gst_rate_on(day)`, picks the rate.
- New, edited and duplicated bills are worked out in one place, `InvoiceProcessor.add_lines_and_totals`, with the rate of the
  bill's own date.
- Credit notes and reports did not need a change. They already use the rate saved on the bill.
- The demo data script also clears the new table. Without this, a new product could get the rate of a deleted one.

With this patch all 398 old tests still pass.

## Good to know when writing tests
- Create a financial year first. Without one, the original app gives two credit notes in a row the same number and crashes.
- Use prices with 2 decimals, because the app saves no more than that. If a price had 3 decimals, the duplicate made by this
  solution can differ from the old bill by a few hundredths.
- The clock must stop before the app is loaded, as in `tests/conftest.py`. If `freezegun` starts later, the first request to
  a URL crashes, and dates that the database columns fill in by themselves still come from the real clock.
