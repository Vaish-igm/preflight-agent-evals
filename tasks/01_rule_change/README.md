# Task 1: Change the rule, keep the past

Not ready yet: the hidden tests and `task.yaml` are still to be written (see `PLAN.md`).

| File | What it is |
|---|---|
| `prompt.md` | The ticket that the AI gets, written by the project owner |
| `policy.md` | The rules, written by the project owner |
| `repo/` | The app that the AI changes |
| `report_card/reference.patch` | A correct solution. The AI never sees it |

## The app
`repo/` holds the `backend` folder and the licence (MIT) of
[Simple Invoicing](https://github.com/nikhilb2/simple-invoicing-free-gst-billing-software),
commit `75ce5d28aa8c02ce35c4ba54d4f9384ac0db1a4d`.

We changed one thing: `backend/app_main.py` now runs the database migrations only on PostgreSQL. The original runs them on
every start, so the app could not start without a database server. On SQLite the tables are created without them.

## Its own tests, offline
Build the image (about 1 minute), then run the tests (about 25 seconds). Both commands start in the project folder.

```
docker build -t preflight-billing -f tasks/01_rule_change/Dockerfile tasks/01_rule_change/repo/backend
docker run --rm --network none --mount "type=bind,source=${PWD}/tasks/01_rule_change/repo,target=/work,readonly" preflight-billing sh -c "cd backend && python -m pytest tests -q -p no:cacheprovider"
```

Result on 31 December 2026: 398 passed, none skipped, the same in 3 runs. Two more runs with the clock moved to 5 January and
1 April 2027 also passed. No test needs a database server or the internet, so none is left out.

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
- Do not freeze the clock before the first request to a URL. FastAPI prepares the input fields of a URL at that moment, and
  `freezegun` breaks this.
