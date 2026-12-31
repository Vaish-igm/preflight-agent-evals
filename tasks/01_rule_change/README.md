# Task 1: Change the rule, keep the past

Not ready yet: the rules, the prompt and the hidden tests are still to be written (see `PLAN.md`).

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
