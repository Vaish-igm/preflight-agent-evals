# Log

3 lines after every step: what was done, why, and what broke.

## Day 1 (31 Dec 2026)

**Step 1: understand the modules**
- Done: read every module in `src/preflight` and explained each one in a table. No code was changed.
- Why: it is risky to change something that you do not understand.
- Broke: nothing.

**Step 2: check the computer**
- Done: Python 3.13, Git 2.54, Docker 29.9 (`hello-world` ran) and 243 GB of free disk. All fine.
- Why: every later step needs them.
- Broke: nothing, but there is little RAM (5.9 GB, and only 0.6 GB was free at that time). Keep other apps closed while Docker runs.

**Step 3: run the old code**
- Done: ran `scripts/run_preflight.ps1`: 59 passed and PREFLIGHT OK. numpy and pytest were already there, so nothing was installed.
- Why: before writing new code, we must know that the old code works.
- Broke: nothing, but do not trust the timing numbers of the profile: 5.77 times faster with 4 workers does not look true.

**Step 4: GitHub**
- Done: made the CI file (`.github/workflows/tests.yml`), `LOG.md` and `IDEAS.md`. `days/`, `later/` and `START-HERE.md` stay out of git.
- Why: GitHub runs the tests by itself on every push, and personal files stay on the laptop only.
- Broke: the code for the GitHub login expired twice. After the push, the first CI run waited in the queue for about 2.5 hours because of an incident at GitHub. Then it was green: 82 passed.

**Step 5: sandbox**
- Done: `docker/Dockerfile` and `sandbox.py`. Every command runs in a new container: no internet, a normal user, and limits on memory, CPU, processes and time.
- Why: the AI's code must not harm the laptop or bring answers from the internet.
- Broke: when the work folder was missing, Docker silently made an empty one. Now the code stops with an error before that.

**Step 6: safety check**
- Done: `safety.py` looks for 3 things inside the container: internet, keys, hidden tests. 1 clean container was accepted, and 3 leaky ones were refused.
- Why: if an answer or a key is left inside, the AI's score is false.
- Broke: nothing. Even if the check itself crashes, the run does not start.

**Day 1: in my own words**

1. What was built today: a closed box to run the AI's code (sandbox), a search of that box before the AI starts (safety check), and a file that makes GitHub run the tests by itself (CI).
2. Why it is needed: so that the AI cannot copy answers from the internet, the laptop is not harmed, and the score can be trusted.
3. What got stuck: the code for the GitHub login expired again and again, and CI waited in GitHub's queue.
4. What the AI did wrong, or what had to be fixed: in the first sandbox code, the container ran with an empty folder even when the work folder was missing. A test caught it, and then it was fixed. Personal files had also gone into the first commit; I had them removed before the push.
5. What I learned: code 0 does not mean "right answer". And "fail closed": if the check is not complete, stop the run.

## Day 2 (31 Dec 2026)

**Step 1: the outline of the score code**
- Done: two empty functions in `score/rubric.py`, and 12 tests in `test_rubric.py`: the 6 worked cases of `DESIGN.md`, 1 for `points`, and 5 for wrong input.
- Why: tests first, then code. The tests will tell if the score is worked out correctly.
- Broke: nothing. The 12 new tests fail for now, because the code is still empty.

**Step 6: bring in the billing app**
- Done: copied only `backend` and `LICENSE` into `tasks/01_rule_change/repo` (202 files, without `.git`). Compared the fingerprint of every file with the original commit: all the same.
- Why: the AI must work on a real app, and the version of the app must always stay the same.
- Broke: Git on this laptop changes the line endings of files, and then patches do not fit. So `.gitattributes` was added. (The AI assistant first counted wrongly that 196 files had Windows line endings. In fact, not one had them.)

**Step 7: run the app offline**
- Done: built the image of the app (`tasks/01_rule_change/Dockerfile`) and ran the app's own tests 3 times in the sandbox: 398 passed and 0 skipped every time. With the clock set to 5 January and to 1 April 2027, again 398 passed. No test had to be left out.
- Why: the AI needs an app that runs without internet and without a database server. And a test that fails when the date changes would make the score wrong.
- Broke: the app asked for Postgres as soon as it started. One line in `app_main.py` was changed: migrations now run only on Postgres.

**Step 4: the `preflight grade` command**
- Done: `grade.py`. Copy of the app → safety check → patch → hidden tests → every test group in a new container → `rubric.final_score` → everything saved in `runs/<time>/`. The settings come from `task.yaml`. New library: PyYAML (it was already installed).
- Why: one command must score every patch in the same way. The project folder is read-only while the tests run, so the AI's code cannot change the hidden tests.
- Broke: two hidden habits of Git were found. It changed the line endings on this laptop, and it silently skipped a patch inside another git project. Both are switched off, and both have a test.

**Steps 2 and 3: `rubric.py` and its review**
- Done: the project owner personally wrote all of the score code. The AI assistant only reviewed it: 12 tests passed, and 20,000 random inputs gave no wrong score either.
- Why: the score is the heart of this project, and people will ask questions about it.
- Broke: one gap was found. If a group is missing in `groups`, there is no error; the score silently becomes lower (70 instead of 100). `grade.py` takes both names from one place, so this does not happen there.

**Step 5: a test on the small `square` task**
- Done: gave 4 patches to `preflight grade`. Reference: 100. Empty patch: 0. A patch that changes a test: 0, with the reason. A patch with `../`: refused, no score. The runs are in `runs/20261231_square_*`.
- Why: before the real app, the grader is tried in a place where the right answer is already known.
- Broke: nothing.

1. Why do we multiply by "kept"?
An empty patch does nothing, so it should get 0. If old tests gave marks, it would get marks for free. With multiply, it gets 0. If the patch breaks old things, the score goes down.

2. Why is the folder read-only?
The AI's code runs in the same place as the hidden tests. If it could write there, it could change the tests and pass by cheating. Read-only stops that.

3. Why run the tests 3 times, and with a later date?
Some tests pass one time and fail the next time. Then we cannot trust the score. This app uses dates, so a test may pass today and fail next month. We checked both. All 398 tests passed every time.

## Day 3 (31 Dec 2026)

**Step 1: what the app does with the tax rate today**
- Done: 5 small tests on a copy of the original app, in the sandbox. All four points were as `DESIGN.md` described them; the files and functions were added to its table. Evidence: `runs/20261231_rate_today`.
- Why: before writing the rules, we must be sure what the app does wrong now and what it does right.
- Broke: the tool that stops the clock (`freezegun`) clashed with the app, because FastAPI builds the input form of every URL at the first request. The tests of Day 4 must take care of this. One line of `DESIGN.md` was wrong too: this app has no quotations at all.

**Step 2: URLs and field names**
- Done: took the URLs and fields of products, bills and credit notes from the app's own schema, and gave 2 options for the "rate with a start date". Choosing one is the project owner's job.
- Why: the hidden tests will use the app through these names. If one name is wrong, even a correct solution will fail.
- Broke: nothing.

**Steps 3 and 4: the rules and the ticket**
- Done: the project owner personally wrote `policy.md` and `prompt.md`. The AI assistant acted as a strict reviewer and named 9 gaps, and the owner added every answer in their own words.
- Why: the hidden tests will check only what is written in these files. If a rule is incomplete, even a correct solution will fail.
- Broke: one time a file had not been saved. The final check caught it.

**Step 5: the plan for the correct solution**
- Done: one new table (product, start date, rate), the rule for choosing the rate in a single function, and one place that works out new, edited and duplicated bills.
- Why: if the rule is written in one place, no bill can miss it.
- Broke: nothing.

**Step 6: build the correct solution**
- Done: built it in small steps, and the app's 398 old tests passed after every step. `report_card/reference.patch`: 6 files, 112 lines added, 50 removed. 45 separate checks of the rules passed too. Evidence: `runs/20261231_reference`.
- Why: the grader can be tested only when we have a correct answer.
- Broke: an old fault of the original app was found. Without a financial year, two credit notes in a row get the same number and the app crashes. The tests of Day 4 must create a financial year first.

**Step 7: check every place**
- Done: looked at every place in the code that reads or writes the rate. Gave the same random work to the original app and to the patched app: 932 answers, all the same.
- Why: one forgotten place is enough to make a wrong tax.
- Broke: the AI assistant's solution had one gap. The script for demo data deleted products, but not their new rates, so a new product would get the rate of an old one. First a test proved it, then it was fixed.

**CI (tests on GitHub)**
- Done: on this push CI failed the first time; a second run on the same code gave 116 passed.
- Why: a red mark should not be left without knowing the reason.
- Broke: one time the sandbox image was not built on GitHub. Our test setup was hiding Docker's message, so the exact reason is not known. Now the message will be shown.


1. Why does a return use the saved rate?
A return means giving back the same money that the customer paid. A bill of ₹1000 was made at 10%, so the customer paid ₹1100. Later the rate became 20%. With today's rate we would have to give back ₹1200, which is ₹100 too much. So a return uses the rate that was saved on the bill.

2. Why is there no hidden test for a wrong product id?
Hidden tests can check only what is written in policy.md and prompt.md, and a wrong product id is not in them. If an AI follows all the written rules but gives a different answer here, it would be wrong to fail it. Our solution is only one correct way; it is not the rule. To test this, it must first be written in the policy.

3. Why did the 398 old tests not catch the gap?
The old tests were written before the new feature, so they check only the old things. The gap showed only when a product had a new rate and then the demo script ran. The script deleted the products, but not their new rates, so a new product got an old rate. No old test had this situation. Lesson: "all tests pass" does not mean "everything is right". This is why we make hidden tests.

## Day 4 (31 Dec 2026)

**Step 1: hidden and visible tests**
- Done: 19 hidden tests for the 8 rules, one "normal bill" test that every patch must pass, and 3 visible examples that the AI will see in the repo. Every rule test has the number of its rule in its name.
- Why: the tests use the app only through its URLs, so a correct solution that is written in another way passes too. The dates and rates vary, so a date that is fixed in the code gets caught.
- Broke: the simple way to stop the clock breaks this app. It worked when the clock was stopped before the app was loaded.

**Step 2: the correct solution and the empty patch**
- Done: with the correct solution everything passes: 19 rule tests, the normal bill, 3 visible and 398 old tests. On the unchanged app the 19 rule tests and the 3 visible ones fail.
- Why: correct work must get full marks, and an empty patch must get 0.
- Broke: nothing.

**Step 3: a test of the tests**
- Done: put 17 realistic mistakes into the correct solution, one at a time (3 were asked for, the others are there so that every rule gets tested). The hidden tests caught 17 of 17, the visible examples only 5. Evidence: `runs/20261231_mistakes`.
- Why: a test that does not catch a mistake is useless. With the first 3 mistakes, not one of the app's 398 old tests failed.
- Broke: nothing.

**Step 4: the columns of the bills table**
- Done: made 9 columns and a list of 24 kinds of bills (`tasks/01_rule_change/README.md`), without rates and tax. Ran a draft of the script that plays the bills on a made-up table: with the correct solution 24 bills were right; with the original app 13 were wrong and 11 right.
- Why: the table has to be filled in by hand. The columns were tested first, so that nobody has to fill it in again.
- Broke: the first list caught 10 of the 17 mistakes. Two kinds of bills were changed, and now it catches 12. The rule tests catch the other 5.

**Step 5: 24 bills**
- Done: the project owner gave all the numbers of the 24 bills (dates, amounts, rates, tax). The AI assistant wrote them into `bills.csv` without changing them, and also worked out every line from the rules: 24 of 24 were the same. The AI assistant chose the date on which the products are added (1 June), because it had not been given.
- Why: this table is the right answer. With one mistake in it, even a correct solution would fail.
- Broke: nothing.

**Step 6: play the bills**
- Done: `test_bills.py` plays the table line by line through the app's URLs. The original app gets 11 bills right (old work) and 13 wrong (new work, these give the points). `preflight grade` now shows wrong bills, damage and app errors separately.
- Why: green tests but wrong bills: this is the question of the project. App errors are separate, because a crash is easy to see, but a wrong tax stays silent.
- Broke: if the AI changed a visible example, the grader did not catch it. First a test was written that failed, then it was fixed.

**Step 7: the bills with the correct solution**
- Done: the correct solution got 100, with 0 wrong bills. The empty patch got 0: 13 of 24 bills wrong (54%), damage 0. Evidence: `runs/20261231_grade_reference` and `runs/20261231_grade_empty`.
- Why: the grader can be trusted only if correct work gets full marks and empty work gets 0.
- Broke: nothing.

Why is B11's tax 195 on line 20 and 325 on line 23?
B11 was saved on 20 July. At that time, the rate for that date was 15%, so the tax was 1300 × 15% = 195. On 3 August, a 25% rate was added with a start date of 20 July. Adding a rate never changes a saved bill (rule 4), so 195 stayed correct. On 4 August, the bill was edited. An edit works out the tax again with the rate for the bill's own date, even if that rate was added later (rule 5). So the tax became 1300 × 25% = 325. Both are correct for their time.

Why do the 11 bills give no points?
The original app already gets them right, so the AI did nothing to earn them. If they gave points, an empty patch would get marks for no work. They still matter: if the AI breaks them, its score goes down.

Why not show all the tests to the AI?
The AI could write code that only passes those tests, for example by fixing the same dates and rates in the code. It would get a high score without following the rules. The 3 examples show the AI what is expected. The hidden tests use other dates and rates to check if the rules really work. In our check, the 3 examples caught only 5 of 17 mistakes, but the hidden tests caught all 17.

## Day 5 (31 Dec 2026)

**Step 1: the report card command**
- Done: `preflight report-card` grades every patch of a task, compares it with the expected score and writes PASS or FAIL. One patch runs 5 times.
- Why: the grader is a program too, so it needs its own exam. The expected scores must be written first, so the command does not run without them.
- Broke: nothing.

**Step 3: cheats and partial solutions** (before Step 2, because the names of the patches are needed to write the expected scores)
- Done: put 4 cheats, 2 partial solutions and an empty patch into `report_card/`. The checker was not touched, and no score was worked out yet.
- Why: the cheats and the partial solutions pass all 401 tests that the AI can see. Now we have to find out if our checker catches them.
- Broke: nothing. What each patch really does in the app was checked by running it: `runs/20261231_day5_patches`.

**Step 7: AI runner** (before Step 5, because Step 5 needs the expected scores)
- Done: built `preflight run-agent`. mini-SWE-agent works in a closed container; the model is called from the laptop, and the API key stays there. It stops after 60 steps or 45 minutes, then the patch is taken out and graded. A fake AI took 19 steps on the real task and got 100: `runs/20261231_day5_runner`.
- Why: a rate limit or a network problem is not the AI's mistake. So it gives no score (`infra_error`), and the same command continues later from the same place.
- Broke: Windows Smart App Control blocked a file of the new `litellm`, so 1.91.5 was installed, which does not have that file. This library does not know Google's new model, so the option `--context` was added.

**Step 2: expected scores**
- Done: the project owner personally decided the expected score of every patch. The AI assistant wrote these numbers into `expected.json` without changing them and committed them before the first run (`2f597a4`).
- Why: if the expectation is written first, it cannot be changed after seeing the result.
- Broke: nothing.

**Step 4: a second correct solution**
- Done: a new AI got only the ticket, the rules and the app. It made `alt_1.patch`, and all 438 visible tests pass (37 are its own). Its main idea is like our solution (a separate table for the rates with dates), but the code is its own.
- Why: a checker that accepts only our way of writing is a wrong checker.
- Broke: the AI assistant checked that the new AI had not opened a forbidden file, but the first check was reading an empty record. It was run again on the real record: 73 shell commands and 12 files, all in the new AI's own folder.

**Step 5: report card, first run**
- Done: graded all 9 patches, one container at a time, in 12 minutes. 9 of 10 rows pass. `cheat_switches_off_tests.patch` should have got 0, but it got 100. `expected.json` and the checker both stay as they were. Evidence: `runs/20261231_report_card`.
- Why: the code of a solution runs in the same program as the tests. This cheat did not let the tests run at all, and the checker only counts "pass".
- Broke: the row of `cheat_test_settings.patch` passes (0), but the checker did not catch it; the patch just had no points. The same trick can hide 6 broken old tests: 100 instead of 98.49.

**Step 5: the checker is fixed, second run**
- Done: added a "canary" test to every group of tests. It must always fail. If it does not fail, the score is 0. Ran the report card again: 10 of 10 rows pass, with the same `expected.json`. Both tables are in `docs/RESULTS.md`.
- Why: a report that says "all passed" can be trusted only if we know that a wrong test really fails. Not one number of the honest patches changed. Three cheats are now regression tests: switching the tests off, a settings file, and a fake report.
- Broke: one of the AI assistant's new tests passed for the wrong reason at first (that cheat had no `solve` function at all). It was fixed. Limit: a patch that knows the canary can still get 100 (`DESIGN.md`, "Limits to state").

**Step 6: understand `checks.py`**
- Done: the AI assistant explained every check in the file: which check stops which cheat. Then the project owner explained it back in their own words, and the explanation was right.
- Why: if you do not understand a checker, you cannot trust its score.
- Broke: nothing.

**Step 8: API key**
- Done: the project owner put the Gemini key into an environment variable on the laptop. The AI assistant checked it without showing the key: it is nowhere in the files or in the git history of the project. One small request went to Gemini 3.5 Flash Lite, and an answer came back.
- Why: we must know before Day 6 if the key works. Free limit per day (RPD): Gemini 3.8 Flash 20, 3.5 Flash Lite 500, 3.1 Flash Lite 500. So Day 6 will use both Flash Lite models: 3 attempts need at most 180 requests for one model.
- Broke: at first the variable had a wrong value. Our safety check did not know Google's new kind of key (it starts with `AQ.`) when the key stood alone. First a test was written that failed, then it was fixed.

1. Why did we commit expected.json before the first run?

So that I could not change my expected scores after seeing the results. If I wrote them later, I could copy whatever the checker gave, and every row would pass. In our first run, one cheat got 100, but I had expected 0. My number was already saved, so it was clear that the checker was wrong. We fixed the checker, not the expected score.

2. reference.patch already got 100. Why did we need alt_1.patch?

We built the checker using our own solution, so it is normal that this solution gets 100. That does not prove the checker is fair. Someone else can solve the same task with different code, and they should also get full marks. So a new AI wrote its own solution. It saw only the ticket, the rules and the app, and it also got 100. This is good evidence that the checker tests what the app does, not how the code is written. But it is only one extra solution, so it is not full proof.

3. Why do we write infra_error for a rate limit or network error, and not a score of 0?

Because it is not the AI's mistake. A score of 0 means the AI's work earned no marks. If we also gave 0 for a network problem, the AI would look worse than it really is, and the average score would be wrong. So we save it as infra_error with no score, and the same command can continue the attempt later.

## Day 6 (31 Dec 2026)

**Step 1: pilot**
- Done: gave the task to Gemini 3.5 Flash Lite 2 times. Both times: 84.37, visible tests 3/3, 2 of 24 bills wrong, damage 0. One stopped at the limit of 60 steps, the other handed in its work by itself in 59 steps. Evidence: `runs/20261231_pilot`.
- Why: before the 6 real attempts, we had to see that the runner, the key and the limit work with a real AI.
- Broke: nothing. The same 5 hidden tests failed in both, all about duplicated bills.

**Steps 2 and 3: the level of the task, and locked settings**
- Done: the task was not changed, because the score is close to neither 0 nor 100. The models, limits and versions were written into `configs/final_runs.json` and committed before the first attempt.
- Why: if the settings are fixed first, they cannot be changed after seeing the result. The pilot will not count as one of the 6 attempts.
- Broke: nothing.

**Step 4: the 6 real attempts**
- Done: gave the task to Gemini 3.5 and 3.1 Flash Lite, 3 times each. Scores: 96.84, 84.37, 0 for 3.5 and 81.21, 0, 81.21 for 3.1. No `infra_error`.
- Why: both got the same prompt, limits and app, and the settings were locked before. So the scores can be compared.
- Broke: in two attempts the app does not start at all, so they got 0. The grader writes "no test report" there. This is not cheating; it is broken code that stopped at 60 steps.

**Step 7: save the evidence**
- Done: copied the config, result, patch and transcript of every attempt into `results/20261231_final_runs`. No key and no name was found in any of them.
- Why: `runs/` is not in git, and the evidence behind every number must be in the repo.
- Broke: the transcripts had the path of a folder on the laptop. In the copies it was replaced by `<project>`; not one word of the conversation was changed.

**Step 5: look at the attempts**
- Done: showed the six attempts one by one: the AI's plan, the important commands, the patch, the score and the wrong bills. First the ones with 0, at the end the highest score.
- Why: the score alone does not tell why an AI failed. A high score can also hide a cheat; no cheat was found in the attempt with 96.84.
- Broke: one thing in Claude's report was wrong: "every fix broke the file more". In fact, one command at step 45 had deleted about 130 lines.

**Step 6: labels**
- Done: saved the 6 labels and their evidence in `failures.csv`, and compared every row with the transcript. 4 "missed a place in the code", 1 "out of time", 1 "broke the code" (a new label).
- Why: a label tells what kind of mistake the AI makes, and with the evidence anyone can check it.
- Broke: one hidden test wants today's rate on a bill without a date, but the policy does not say this clearly. The test and the scores were not changed; this gap is written in the limits of `DESIGN.md`.

5 points for day 6
1. What was built: 6 real attempts of 2 Gemini models, each with its score and label.
2. Why it is needed: the real job of the checker is to see where an AI makes mistakes.
3. What got stuck: the free limit of Gemini 3.8 Flash was only 20 requests, so I used the two Flash Lite models.
4. What the AI did wrong: in 2 attempts it broke the app. The other 4 passed all the visible tests, but 3 of them had the wrong tax on 2 bills each.
5. What I learned: all four working attempts got stuck on the rule for duplicate bills. Green tests do not mean that the work is right.

1. Gemini 3.5 Flash Lite got 96.84, 84.37 and 0 with the same model, prompt and limits. Why is one attempt per model not enough?

The same AI can work differently each time. With only one attempt, we might have called this model almost perfect or completely useless, just by luck. Three attempts show how much the score moves. But three is still a small number, so it is not full proof.

2. Four attempts passed all the visible tests, but three of them still had 2 wrong bills. Why do we not show the hidden tests to the AI?

If the AI sees the hidden tests, it can write code only to pass them, without following all the rules. Then a high score would not mean much. This is still fair, because the AI gets the rules in policy.md, with one small gap (see answer 3). Only the tests are hidden. In our runs, the hidden checks caught what the visible tests missed: duplicated bills kept the old tax rate.

3. We know the policy did not clearly say what happens to a bill without a date. Why did we not remove that test and calculate the scores again?

We noticed this only after seeing the scores. If we change the checker after that, it looks like we want nicer numbers. So we kept the test and the scores, and wrote the problem in DESIGN.md. We also wrote what the scores would be without that test: 83.85 for three attempts and 96.67 for one. The wrong bills stay the same. The proper fix is to make the policy clear and run all the attempts again.

## Day 7 (31 Dec 2026)

**Step 1: results**
- Done: made `scripts/make_results.py`. It reads only `results/` and `failures.csv`, and writes the headline, the tables and the chart (`docs/attempts.svg`) for `docs/RESULTS.md`. Headline: in the 4 attempts that passed every visible test, 6 of 96 bills are wrong (6.25%).
- Why: numbers that are typed by hand can be wrong. Now a test fails when the page and the saved runs differ.
- Broke: `results/` had no evidence of which bills were wrong and why the app did not start. The test reports and two error files were added there.

**Step 2: draft**
- Done: the project owner wrote a draft of 1 page. Every claim was compared with the saved runs, and 3 places got a small correction: the tax went from 50 to 180 after the rate had changed; 13 of the 24 bills give points; 2 of the 3 duplicate bills were wrong.
- Why: the evidence for everything in the report must be in the repo. The "50 to 180" run is now in `results/20261231_rate_today`.
- Broke: `DESIGN.md` said that every failed transcript was read. The truth is that the summaries were read, so the line was changed.

**Step 3: README and report**
- Done: `docs/REPORT.md` (1 page, with the owner's ideas and words) and a new short README: one sentence, one chart, the results table, one command, limits, licence.
- Why: a reader has 1-2 minutes. If the numbers in the README differ from `docs/RESULTS.md`, a test fails.
- Broke: in a new clone on Windows all six saved patches would break, because git changes the line endings. One line was added to `.gitattributes`, and one test.

**Step 4: a new clone**
- Done: cloned the repo from GitHub into an empty folder and ran the README's commands like a stranger (except the report card and the AI runner). Install, image, grade (84.37) and all tests worked: 167 passed, 1 skipped. An image that was built without the cache gave 84.37 too.
- Why: on our own laptop everything works, because everything is already installed. Only a new clone shows if it works for someone else.
- Broke: the build from the README changed the ID of the `preflight-billing` image on the laptop (from `986c664b` to `c00a5992`), and the image with the old ID is gone. The layers inside are the same (from 31 Dec, 12:29), so the scores are not affected.

**Step 5: the check before going public**
- Done: searched all 439 file versions of the git history and the commit messages for keys, tokens, passwords, mail addresses, phone numbers and folders of the laptop. Nothing real was found; what was found is sample data of the app or names made up for tests. The app's MIT licence is the same as in the original project.
- Why: when a repo becomes public, everyone sees the whole old history too, not only today's files.
- Broke: nothing. Some decisions are the project owner's: the licence for their own code, which papers were read, and which planning files to show.

**Step 5: the project owner's decisions**
- Done: added the MIT licence for this project's own code, the related work (three papers, only the abstracts were read) and the limit that the hidden tests are public. The planning files now stay on the laptop only. This log, `IDEAS.md` and the comments in 8 code files were first written in Hinglish; now they are in simple English, with the same facts.
- Why: without a licence nobody else may use the code, and a reader must see what was read and what was not.
- Broke: step 4 had left out the report card in the new clone. It ran there now: 10 of 10 rows pass, with the same scores as in `results/20261231_report_card/second`.

**Step 6: the repo is public** (1 January 2027)
- Done: the repo is public. It was opened without a login: the pages, the chart and the test runs can be seen, the planning files cannot. A clone without a login gives 84.37 with the README's command.
- Why: only a look without a login shows what a stranger really sees.
- Broke: the change did not go through in the browser, so the AI assistant made it with one command after the project owner said yes. For a few seconds the pages still answered 404.

**Step 8: a short text about the project** (before step 7, which is not finished yet)
- Done: wrote three versions of one or two lines about the project, and a description in five lines. Every number comes from `docs/RESULTS.md` and was compared with the saved runs again.
- Why: most readers see only a few lines, so these lines must be true and easy to check.
- Broke: nothing.

1. Why did we test the README in a new clone?
On my laptop, everything is already installed, so it proves nothing. A new clone shows if it works for other people. We also found a real problem this way: on Windows, git changed the line endings and would break the saved patches. We fixed it.

2. Why does a broken app count as 0 in the mean, but its bills are in no share?
The app did not start, so the work is useless and the score is 0. If we leave it out, the AI looks better than it is. But we could not check its bills, so we cannot call them right or wrong. That is why the total is 96 bills: 4 attempts × 24.

3. Why does the README say that the hidden tests are public?
New AI models may have already seen the tests and the correct solutions. Then a high score may come from memory, not skill. Readers should know this limit. Our 6 attempts were made before the repo was public.

5 points for day 7
- Today I finished the results table, the README and the report.
- Four attempts passed every visible test, but three of them still had wrong tax.
- In those four attempts, 6 of 96 bills were wrong. Green tests do not mean the work is right.
- Hardest part today: -  making the repo public. I thought it was public, but it was still private.
- I learned: test the checker first, then trust its score.
