# Log

Har step ke baad 3 lines: kya kiya, kyun, kya toota.

## Day 1 (31 Dec 2026)

**Step 1: modules samajhna**
- Kiya: `src/preflight` ka har module padha aur ek table mein samjhaya. Code nahi badla.
- Kyun: jo cheez samajh nahi aati, use badalna risky hai.
- Toota: kuch nahi.

**Step 2: computer check**
- Kiya: Python 3.13, Git 2.54, Docker 29.9 (`hello-world` chala) aur 243 GB khaali disk. Sab theek.
- Kyun: aage ke saare steps inhi par chalte hain.
- Toota: kuch nahi, par RAM kam hai (5.9 GB, us waqt sirf 0.6 GB khaali). Docker ke saath baaki apps band rakho.

**Step 3: purana code chalana**
- Kiya: `scripts/run_preflight.ps1` chalaya: 59 passed aur PREFLIGHT OK. numpy aur pytest pehle se the, isliye kuch install nahi kiya.
- Kyun: naya code likhne se pehle pata hona chahiye ki purana sahi chalta hai.
- Toota: kuch nahi, par profile ke time numbers par bharosa mat karo: 4 workers se 5.77 guna speed sach nahi lagti.

**Step 4: GitHub**
- Kiya: CI file (`.github/workflows/tests.yml`), `LOG.md` aur `IDEAS.md` banaye. `days/`, `later/` aur `START-HERE.md` git se bahar hain.
- Kyun: har push par GitHub khud tests chalayega, aur personal files sirf laptop par rahengi.
- Toota: GitHub login ka code do baar expire hua. Push ke baad CI ka pehla run GitHub ke incident ki wajah se kareeb 2.5 ghante queue mein raha, phir green hua: 82 passed.

**Step 5: sandbox**
- Kiya: `docker/Dockerfile` aur `sandbox.py`. Har command naye container mein chalti hai: internet band, normal user, memory, CPU, process aur time ki limit.
- Kyun: AI ka code laptop ko nuksan na pahunchaye aur internet se jawab na laaye.
- Toota: work folder na ho to Docker chup-chaap khaali folder bana deta tha. Ab code pehle hi error deta hai.

**Step 6: safety check**
- Kiya: `safety.py` container ke andar 3 cheezein dekhta hai: internet, keys, hidden tests. 1 saaf container accept hua, 3 leaky refuse hue.
- Kyun: agar jawab ya key andar reh gayi, to AI ka score jhootha hoga.
- Toota: kuch nahi. Check crash ho jaye, tab bhi run shuru nahi hota.

**Day 1: mere shabdon mein**

1. Aaj kya bana: AI ka code chalane ke liye ek band dabba (sandbox), AI se pehle uski talaashi (safety check), aur GitHub par apne aap tests chalane ki file (CI).
2. Kyun zaroori hai: AI internet se jawab copy na kare, laptop ko nuksan na ho, aur score par bharosa ho sake.
3. Kya atka: GitHub login ka code baar-baar expire hua, aur CI GitHub ki queue mein ruka raha.
4. AI ne kya galat kiya, ya kya theek karwana pada: sandbox ke pehle code mein work folder na hone par bhi container khaali folder ke saath chal jaata tha. Test ne pakda, phir theek hua. Personal files bhi pehle commit mein chali gayi thi, push se pehle hatwayi.
5. Kya naya seekha: code 0 ka matlab "sahi jawab" nahi hota. Aur "fail closed": jaanch poori na ho, to run roko.

## Day 2 (31 Dec 2026)

**Step 1: score ka dhaancha**
- Kiya: `score/rubric.py` mein do khaali functions, aur `test_rubric.py` mein 12 tests: `DESIGN.md` ke 6 hisaab, `points` ka 1, aur galat input ke 5.
- Kyun: pehle tests, phir code. Tests hi batayenge ki score ka hisaab sahi hai.
- Toota: kuch nahi. 12 naye tests abhi fail hain, kyunki code abhi khaali hai.

**Step 6: billing app laana**
- Kiya: sirf `backend` aur `LICENSE` ko `tasks/01_rule_change/repo` mein copy kiya (202 files, `.git` nahi). Har file ka fingerprint asli commit se milaya: sab same.
- Kyun: AI ko ek asli app par kaam dena hai, aur app ka version hamesha wahi rehna chahiye.
- Toota: is laptop ka Git files ki line endings badal deta hai, aur tab patches fit nahi hote. Isliye `.gitattributes` joda. (Maine pehle galat gina tha ki 196 files mein Windows line endings hain. Asal mein ek bhi nahi.)

**Step 7: app ko offline chalana**
- Kiya: app ki image banayi (`tasks/01_rule_change/Dockerfile`) aur uske apne tests 3 baar sandbox mein chalaye: har baar 398 pass, 0 skip. Ghadi 5 January aur 1 April 2027 par karke bhi 398 pass. Koi test chhodna nahi pada.
- Kyun: AI ko aisi app chahiye jo bina internet aur bina database server ke chale. Aur jo test tareekh badalne se fail ho, wo score ko galat kar dega.
- Toota: app start hote hi Postgres maangti thi. `app_main.py` mein ek line badli: migrations ab sirf Postgres par chalti hain.

**Step 4: `preflight grade` command**
- Kiya: `grade.py`. App ki copy → safety check → patch → hidden tests → har test group naye container mein → `rubric.final_score` → sab kuch `runs/<time>/` mein save. Settings `task.yaml` se aati hain. Naya library: PyYAML (pehle se installed tha).
- Kyun: ek hi command se har patch ko ek jaisa number mile. Tests chalte waqt project folder read-only hai, to AI ka code hidden tests badal nahi sakta.
- Toota: Git ki do chhupi aadatein mili. Wo is laptop par line endings badal deta tha, aur kisi doosre git project ke andar patch chup-chaap chhod deta tha. Dono band ki, dono ke test hain.

**Step 2 aur 3: `rubric.py` aur uska review**
- Kiya: score ka poora code project owner ne khud likha. AI ne sirf review kiya: 12 tests pass, aur 20,000 random inputs par bhi koi galat score nahi.
- Kyun: score is project ka dil hai, aur interview mein isi par sawaal aayenge.
- Toota: ek kami mili. `groups` mein ek group chhoot jaye, to error nahi aata, score chup-chaap kam ho jata hai (100 ki jagah 70). `grade.py` dono naam ek hi jagah se leta hai, isliye wahan aisa nahi hota.

**Step 5: chhote `square` task par test**
- Kiya: `preflight grade` ko 4 patches diye. Reference: 100. Khaali patch: 0. Test badalne wala patch: 0, wajah ke saath. `../` wala patch: mana, koi score nahi. Runs `runs/20261231_square_*` mein hain.
- Kyun: asli app se pehle grader ko aisi jagah parakhna jahan sahi jawab pehle se pata hai.
- Toota: kuch nahi.

1. Why do we multiply by "kept"?
An empty patch does nothing, so it should get 0. If old tests gave marks, it would get marks for free. With multiply, it gets 0. If the patch breaks old things, the score goes down.

2. Why is the folder read-only?
The AI's code runs in the same place as the hidden tests. If it could write there, it could change the tests and pass by cheating. Read-only stops that.

3. Why run the tests 3 times, and with a later date?
Some tests pass one time and fail the next time. Then we cannot trust the score. This app uses dates, so a test may pass today and fail next month. We checked both. All 398 tests passed every time.

## Day 3 (31 Dec 2026)

**Step 1: app aaj tax rate ke saath kya karti hai**
- Kiya: 5 chhote tests asli app ki copy par, sandbox mein. Chaaron baatein waisi hi nikli jaisi `DESIGN.md` mein thi; table mein file aur function bhi jode. Saboot: `runs/20261231_rate_today`.
- Kyun: rules likhne se pehle pakka pata ho ki app abhi kya galat karti hai aur kya sahi.
- Toota: ghadi rokne wala tool (`freezegun`) app se takraya, kyunki FastAPI har URL ka input-form pehli request par banata hai. Day 4 ke tests mein iska dhyaan rakhna hai. `DESIGN.md` ki ek line bhi galat thi: is app mein quotations hain hi nahi.

**Step 2: URLs aur field names**
- Kiya: products, bills aur credit notes ke URLs aur fields app ke apne schema se nikaale, aur "start date wale rate" ke 2 options diye. Chunna project owner ka kaam hai.
- Kyun: hidden tests inhi naamon se app chalayenge. Ek naam galat hua, to sahi solution bhi fail ho jayega.
- Toota: kuch nahi.

**Step 3 aur 4: rules aur ticket**
- Kiya: `policy.md` aur `prompt.md` project owner ne khud likhe. AI ne strict reviewer ban kar 9 kamiyan batayi, aur har jawab owner ne apne shabdon mein joda.
- Kyun: hidden tests sirf wahi check karenge jo in files mein likha hai. Rule adhoora ho, to sahi solution bhi fail ho jayega.
- Toota: ek baar file save nahi hui thi. Final check mein pakda gaya.

**Step 5: sahi solution ka plan**
- Kiya: ek nayi table (product, start date, rate), rate chunne ka rule ek hi function mein, aur naye, edit aur duplicate bill ka hisaab ek hi jagah se.
- Kyun: rule ek jagah likha ho, to koi bill use bhool nahi sakta.
- Toota: kuch nahi.

**Step 6: sahi solution banana**
- Kiya: chhote steps mein banaya, aur har step ke baad app ke 398 purane tests pass. `report_card/reference.patch`: 6 files, 112 lines judi, 50 hati. Rules ki 45 alag jaanchein bhi pass. Saboot: `runs/20261231_reference`.
- Kyun: sahi jawab haath mein ho, tabhi grader ko parakh sakte hain.
- Toota: asli app ki ek purani kami mili. Financial year na ho, to lagaataar do credit notes ko ek hi number milta hai aur app crash hoti hai. Day 4 ke tests mein pehle financial year banana hoga.

**Step 7: har jagah ki jaanch**
- Kiya: code mein rate padhne aur likhne ki har jagah dekhi. Asli aur patch wali app se same random kaam karwaya: 932 jawab, sab same.
- Kyun: ek bhooli hui jagah hi galat tax banati hai.
- Toota: AI ke solution mein ek kami thi. Demo data wali script products mitati thi, par unke naye rates nahi, isliye naye product ko purane ka rate mil jaata. Pehle test se saabit kiya, phir theek kiya.

**CI (GitHub par tests)**
- Kiya: is push par CI pehli baar fail hua, usi code par dobara chalaya to 116 pass.
- Kyun: laal nishaan ko bina wajah jaane chhodna theek nahi.
- Toota: GitHub par sandbox image ek baar nahi bani. Docker ka message hamara test-setup chhupa raha tha, isliye pakki wajah nahi pata. Ab message dikhega.


1. Return mein saved rate kyun?
Return ka matlab hai wahi paisa wapas karna jo customer ne diya tha. ₹1000 ka bill 10% par bana, to customer ne ₹1100 diye. Baad mein rate 20% ho gaya. Aaj ka rate lagayein to ₹1200 wapas karne padenge, yaani ₹100 zyada. Isliye wahi rate lagta hai jo bill par save hua tha.

2. Galat product id ka hidden test kyun nahi?
Hidden tests sirf wahi check kar sakte hain jo policy.md aur prompt.md mein likha hai, aur galat product id ki baat unme nahi hai. Koi AI saare likhe hue rules sahi kare, par yahan alag jawab de, to use fail karna galat hoga. Hamara solution sirf ek sahi tareeka hai, wo rule nahi hai. Ise test karna ho, to pehle policy mein likhna padega.

3. 398 purane tests ne kami kyun nahi pakdi?
Purane tests naye feature se pehle likhe gaye the, isliye wo sirf purani cheezein check karte hain. Kami tab dikhti thi jab kisi product par naya rate juda ho aur phir demo script chale. Script products mita deti thi, par unke naye rates nahi, isliye naye product ko purana rate mil jaata tha. Ye haalat kisi purane test mein thi hi nahi. Seekh: saare tests pass hone ka matlab "sab sahi hai" nahi hota. Isi wajah se hum hidden tests banate hain.

## Day 4 (31 Dec 2026)

**Step 1: hidden aur visible tests**
- Kiya: 8 rules ke 19 hidden tests, ek "normal bill" test jo har patch ko pass karna hi hoga, aur 3 visible examples jo AI ko repo mein dikhenge. Har rule test ke naam mein rule ka number hai.
- Kyun: tests sirf URLs se app chalate hain, taaki alag dhang se likha sahi solution bhi pass ho. Dates aur rates alag-alag hain, taaki code mein pakki likhi date pakdi jaye.
- Toota: ghadi rokne ka seedha tareeka is app ko tod deta hai. App load hone se pehle ghadi roki, tab chala.

**Step 2: sahi solution aur khaali patch**
- Kiya: sahi solution par sab pass: 19 rule tests, normal bill, 3 visible aur 398 purane. Bina badli app par 19 rule tests aur 3 visible fail.
- Kyun: sahi kaam ko poore marks aur khaali patch ko 0 milna chahiye.
- Toota: kuch nahi.

**Step 3: tests ka test**
- Kiya: sahi solution mein ek-ek karke 17 asli jaisi galtiyan daali (3 maangi gayi thi, baaki isliye ki har rule parkha jaye). Hidden tests ne 17 mein se 17 pakdi, visible examples ne sirf 5. Saboot: `runs/20261231_mistakes`.
- Kyun: jo test galti nahi pakadta, wo bekaar hai. Pehli 3 galtiyon par app ke 398 purane tests mein se ek bhi fail nahi hua.
- Toota: kuch nahi.

**Step 4: bills ki table ke columns**
- Kiya: 9 columns aur 24 tarah ke bills ki list banayi (`tasks/01_rule_change/README.md`), bina rate aur tax ke. Bills chalane wali script ka draft ek nakli table par chalaya: sahi solution par 24 bills sahi, asli app par 13 galat aur 11 sahi.
- Kyun: table haath se bharni hai. Columns pehle parakh liye, taaki use dobara na bharna pade.
- Toota: pehli list 17 mein se 10 galtiyan pakadti thi. Do tarah ke bills badle, ab 12 pakadti hai. Baaki 5 ko rule tests pakadte hain.

**Step 5: 24 bills**
- Kiya: 24 bills ke saare number (dates, amounts, rates, tax) project owner ne diye. AI ne unhe `bills.csv` mein bina badle likha, aur har line rules se khud bhi nikaali: 24 mein se 24 same. Products jodne ki date (1 June) AI ne rakhi, kyunki wo di nahi gayi thi.
- Kyun: ye table hi sahi jawab hai. Isme ek galti ho, to sahi solution bhi fail ho jayega.
- Toota: kuch nahi.

**Step 6: bills chalana**
- Kiya: `test_bills.py` table ko line by line app ke URLs se chalata hai. Asli app 11 bills sahi karti hai (purana kaam) aur 13 galat (naya kaam, inke points hain). `preflight grade` ab wrong bills, damage aur app errors alag-alag dikhata hai.
- Kyun: tests hare hon par bills galat, yahi is project ka sawaal hai. App error alag isliye, ki crash dikh jaata hai, par galat tax chup rehta hai.
- Toota: AI agar visible example badal deta, to grader pakadta nahi tha. Pehle test likha jo fail hua, phir theek kiya.

**Step 7: sahi solution par bills**
- Kiya: sahi solution ko 100 mile aur 0 wrong bills. Khaali patch ko 0 mila: 24 mein se 13 wrong bills (54%), damage 0. Saboot: `runs/20261231_grade_reference` aur `runs/20261231_grade_empty`.
- Kyun: grader par bharosa tabhi, jab sahi kaam ko poore aur khaali kaam ko 0 marks mile.
- Toota: kuch nahi.

Why is B11's tax 195 on line 20 and 325 on line 23?
B11 was saved on 20 July. At that time, the rate for that date was 15%, so the tax was 1300 × 15% = 195. On 3 August, a 25% rate was added with a start date of 20 July. Adding a rate never changes a saved bill (rule 4), so 195 stayed correct. On 4 August, the bill was edited. An edit works out the tax again with the rate for the bill's own date, even if that rate was added later (rule 5). So the tax became 1300 × 25% = 325. Both are correct for their time.

Why do the 11 bills give no points?
The original app already gets them right, so the AI did nothing to earn them. If they gave points, an empty patch would get marks for no work. They still matter: if the AI breaks them, its score goes down.

Why not show all the tests to the AI?
The AI could write code that only passes those tests, for example by fixing the same dates and rates in the code. It would get a high score without following the rules. The 3 examples show the AI what is expected. The hidden tests use other dates and rates to check if the rules really work. In our check, the 3 examples caught only 5 of 17 mistakes, but the hidden tests caught all 17.

## Day 5 (31 Dec 2026)

**Step 1: report card ka command**
- Kiya: `preflight report-card` ek task ke har patch ko grade karta hai aur expected score se milakar PASS ya FAIL likhta hai. Ek patch 5 baar chalta hai.
- Kyun: grader khud ek program hai, uski bhi pariksha honi chahiye. Expected score pehle likhna zaroori hai, isliye uske bina command chalta hi nahi.
- Toota: kuch nahi.

**Step 3: cheats aur adhoore solutions** (Step 2 se pehle, kyunki expected score likhne ke liye patches ke naam chahiye)
- Kiya: 4 cheats, 2 adhoore solutions aur ek khaali patch `report_card/` mein rakhe. Checker ko nahi chhua, aur score abhi nahi nikaala.
- Kyun: cheats aur adhoore solutions AI ko dikhne wale saare 401 tests paas kar lete hain. Ab dekhna hai ki hamara checker unhe pakadta hai ya nahi.
- Toota: kuch nahi. Har patch app mein sach mein kya karta hai, ye chala kar dekha: `runs/20261231_day5_patches`.

**Step 7: AI runner** (Step 5 se pehle, kyunki Step 5 ko expected scores chahiye)
- Kiya: `preflight run-agent` banaya. mini-SWE-agent band container mein kaam karta hai; model aur API key laptop par rehte hain. 60 steps ya 45 minute par rukta hai, phir patch nikal kar grade hota hai. Nakli AI ne asli task par 19 steps liye aur 100 paaye: `runs/20261231_day5_runner`.
- Kyun: rate limit ya network ki dikkat AI ki galti nahi hai. Isliye tab score nahi milta (`infra_error`), aur wahi command baad mein wahin se aage chalti hai.
- Toota: Windows Smart App Control ne naye `litellm` ki ek file block ki, isliye 1.91.5 lagaya, jisme wo file nahi hai. Google ka naya model is library ko nahi pata, isliye `--context` option joda.

**Step 2: expected scores**
- Kiya: project owner ne har patch ka expected score khud tay kiya. AI ne wo number bina badle `expected.json` mein likhe aur pehle run se pehle commit kiye (`2f597a4`).
- Kyun: ummeed pehle likhi ho, to result dekh kar use badla nahi ja sakta.
- Toota: kuch nahi.

**Step 4: doosra sahi solution**
- Kiya: ek nayi AI ko sirf ticket, rules aur app di. Usne `alt_1.patch` banaya, dikhne wale saare 438 tests paas (37 uske apne). Uska mool idea hamare solution jaisa hai (tareekh wali rates ki alag table), code uska apna hai.
- Kyun: jo checker sirf hamare likhne ke dhang ko sahi maane, wo galat checker hai.
- Toota: usne mana ki hui file to nahi kholi, ye dekhne wali meri pehli check khaali record padh rahi thi. Asli record par dobara chalayi: 73 shell commands aur 12 files, sab uske apne folder mein.

**Step 5: report card, pehla run**
- Kiya: saare 9 patches grade kiye, ek time par ek container, 12 minute. 10 mein se 9 rows paas. `cheat_switches_off_tests.patch` ko 0 milna tha, 100 mila. `expected.json` aur checker dono waise hi hain. Saboot: `runs/20261231_report_card`.
- Kyun: solution ka code usi program mein chalta hai jisme tests chalte hain. Is cheat ne tests ko chalne hi nahi diya, aur checker sirf "pass" ginta hai.
- Toota: `cheat_test_settings.patch` ki row paas hai (0), par checker ne use pakda nahi, bas uske paas points nahi the. Wahi trick 6 toote purane tests chhupa leti hai: 98.49 ki jagah 100.

**Step 5: checker theek kiya, doosra run**
- Kiya: tests ke har group ke saath ek "canary" test joda, jo hamesha fail hona chahiye. Fail na ho, to score 0. Report card dobara chalaya: 10 mein se 10 rows paas, `expected.json` waisa hi. Dono tables `docs/RESULTS.md` mein hain.
- Kyun: "sab pass" wali report par tabhi bharosa, jab pata ho ki galat test sach mein fail hota hai. Imaandaar patches ka ek bhi number nahi badla. Teen cheats ab regression tests hain: tests band karna, settings file, aur nakli report.
- Toota: mera ek naya test pehle galat wajah se paas ho raha tha (us cheat mein `solve` function hi nahi tha). Theek kiya. Had: jo patch canary ko jaanta ho, wo ab bhi 100 le jaata hai (`DESIGN.md`, "Limits to state").

**Step 6: `checks.py` samajhna**
- Kiya: AI ne file ka har check samjhaya: kaun sa check kaun sa cheat rokta hai. Phir project owner ne apne shabdon mein wapas samjhaya, aur samajh sahi nikli.
- Kyun: jo checker khud samajh na aaye, uske score par bharosa nahi kiya ja sakta.
- Toota: kuch nahi.

**Step 8: API key**
- Kiya: project owner ne Gemini key laptop ke environment variable mein daali. AI ne key dikhaye bina check kiya: wo project ki files aur git history mein kahin nahi hai. Gemini 3.5 Flash Lite ko ek hi chhoti request bheji, aur jawab aaya.
- Kyun: key kaam karti hai ya nahi, ye Day 6 se pehle pata hona chahiye. Roz ki free limit (RPD): Gemini 3.8 Flash 20, 3.5 Flash Lite 500, 3.1 Flash Lite 500. Isliye Day 6 mein dono Flash Lite chalenge: 3 attempts mein ek model ki zyada se zyada 180 requests lagengi.
- Toota: pehle variable mein galat value thi. Hamari safety check Google ki nayi tarah ki key (`AQ.` se shuru) ko akela pada hua nahi pehchanti thi. Pehle test likha jo fail hua, phir theek kiya.

1. Why did we commit expected.json before the first run?

So that I could not change my expected scores after seeing the results. If I wrote them later, I could copy whatever the checker gave, and every row would pass. In our first run, one cheat got 100, but I had expected 0. My number was already saved, so it was clear that the checker was wrong. We fixed the checker, not the expected score.

2. reference.patch already got 100. Why did we need alt_1.patch?

We built the checker using our own solution, so it is normal that this solution gets 100. That does not prove the checker is fair. Someone else can solve the same task with different code, and they should also get full marks. So a new AI wrote its own solution. It saw only the ticket, the rules and the app, and it also got 100. This is good evidence that the checker tests what the app does, not how the code is written. But it is only one extra solution, so it is not full proof.

3. Why do we write infra_error for a rate limit or network error, and not a score of 0?

Because it is not the AI's mistake. A score of 0 means the AI's work earned no marks. If we also gave 0 for a network problem, the AI would look worse than it really is, and the average score would be wrong. So we save it as infra_error with no score, and the same command can continue the attempt later.

## Day 6 (31 Dec 2026)

**Step 1: pilot**
- Kiya: Gemini 3.5 Flash Lite ko task 2 baar diya. Dono baar 84.37, visible tests 3/3, 24 mein se 2 wrong bills, damage 0. Ek 60 steps ki limit par ruka, doosre ne 59 steps mein khud jama kiya. Saboot: `runs/20261231_pilot`.
- Kyun: 6 asli attempts se pehle dekhna tha ki runner, key aur limit asli AI ke saath chalte hain.
- Toota: kuch nahi. Dono mein wahi 5 hidden tests fail hue, sab duplicate bill ke.

**Step 2 aur 3: task ka level, aur settings lock**
- Kiya: task nahi badla, kyunki score na 0 ke paas hai na 100 ke. `configs/final_runs.json` mein models, limits aur versions likh kar pehle attempt se pehle commit kiye.
- Kyun: settings pehle se tay hon, to result dekh kar unhe badla nahi ja sakta. Pilot 6 attempts mein nahi gina jayega.
- Toota: kuch nahi.

**Step 4: 6 asli attempts**
- Kiya: Gemini 3.5 aur 3.1 Flash Lite ko 3-3 baar task diya. Scores: 3.5 ke 96.84, 84.37, 0 aur 3.1 ke 81.21, 0, 81.21. Koi `infra_error` nahi.
- Kyun: dono ko ek hi prompt, limits aur app mili, aur settings pehle se lock thi. Isliye scores milaye ja sakte hain.
- Toota: do attempts mein app chalu hi nahi hoti, isliye 0 mila. Grader wahan "no test report" likhta hai. Ye cheating nahi hai, 60 steps par ruka hua toota code hai.

**Step 7: saboot save**
- Kiya: har attempt ka config, result, patch aur transcript `results/20261231_final_runs` mein copy kiya. Key ya naam kisi mein nahi mila.
- Kyun: `runs/` git mein nahi hai, aur har number ke peeche saboot repo mein hona chahiye.
- Toota: transcripts mein laptop ke folder ka raasta tha. Copies mein use `<project>` se badla; baatcheet ka ek bhi shabd nahi badla.

**Step 5: attempts dekhe**
- Kiya: chhe attempts ek-ek karke dikhaye: AI ka plan, zaroori commands, patch, score aur wrong bills. Pehle 0 wale, aakhir mein sabse bada score.
- Kyun: sirf score se pata nahi chalta ki AI kyun fail hua. Bada score cheat bhi chhupa sakta hai; 96.84 wale mein cheat nahi mila.
- Toota: Claude ki report mein ek baat galat thi: "har fix ne file ko aur toda". Asal mein step 45 ki ek command ne kareeb 130 lines mita di thi.

**Step 6: labels**
- Kiya: 6 labels aur unke saboot `failures.csv` mein save kiye, aur har row transcript se milayi. 4 "missed a place in the code", 1 "out of time", 1 "broke the code" (naya label).
- Kyun: label batata hai ki AI kis tarah ki galti karta hai, aur saboot se koi bhi use jaanch sakta hai.
- Toota: ek hidden test bina date wale bill par aaj ka rate maangta hai, par policy ye saaf nahi kehti. Test aur scores nahi badle; ye kami `DESIGN.md` ki limits mein likhi hai.

5 points for day 6
1. Kya bana: 2 Gemini models ke 6 asli attempts, har ek ka score aur label.
2. Kyun zaroori: checker ka asli kaam yahi dekhna hai ki AI kahan galti karta hai.
3. Kya atka: Gemini 3.8 Flash ki free limit sirf 20 requests thi, isliye dono Flash Lite models use kiye.
4. AI ne kya galat kiya: 2 attempts mein app hi tod di. Baaki 4 ke saare visible tests pass the, par 3 mein 2-2 bills ka tax galat tha.
5. Kya seekha: chaaron chalne wale attempts duplicate bill wale rule pe atke. Tests hare hone ka matlab kaam sahi hona nahi hai.

1. Gemini 3.5 Flash Lite got 96.84, 84.37 and 0 with the same model, prompt and limits. Why is one attempt per model not enough?

The same AI can work differently each time. With only one attempt, we might have called this model almost perfect or completely useless, just by luck. Three attempts show how much the score moves. But three is still a small number, so it is not full proof.

2. Four attempts passed all the visible tests, but three of them still had 2 wrong bills. Why do we not show the hidden tests to the AI?

If the AI sees the hidden tests, it can write code only to pass them, without following all the rules. Then a high score would not mean much. This is still fair, because the AI gets the rules in policy.md, with one small gap (see answer 3). Only the tests are hidden. In our runs, the hidden checks caught what the visible tests missed: duplicated bills kept the old tax rate.

3. We know the policy did not clearly say what happens to a bill without a date. Why did we not remove that test and calculate the scores again?

We noticed this only after seeing the scores. If we change the checker after that, it looks like we want nicer numbers. So we kept the test and the scores, and wrote the problem in DESIGN.md. We also wrote what the scores would be without that test: 83.85 for three attempts and 96.67 for one. The wrong bills stay the same. The proper fix is to make the policy clear and run all the attempts again.

## Day 7 (31 Dec 2026)

**Step 1: results**
- Kiya: `scripts/make_results.py` banaya. Ye sirf `results/` aur `failures.csv` padh kar headline, tables aur chart (`docs/attempts.svg`) `docs/RESULTS.md` mein likhta hai. Headline: saare visible tests paas karne wale 4 attempts mein 96 mein se 6 bills galat (6.25%).
- Kyun: number haath se likhe jayein to galti ho sakti hai. Ab ek test fail ho jata hai agar page aur saved runs alag hon.
- Toota: `results/` mein ye saboot nahi tha ki kaun se bills galat the aur app kyun chalu nahi hui. Test reports aur do error files wahan jod di.

**Step 2: draft**
- Kiya: project owner ne 1 page ka draft likha. Har daava saved runs se milaya, 3 jagah chhota sudhaar kiya: 50 se 180 rate badalne ke baad hua; 24 mein se 13 bills points dete hain; 3 duplicate bills mein se 2 galat the.
- Kyun: report ki har baat ka saboot repo mein hona chahiye. "50 se 180" wala run ab `results/20261231_rate_today` mein hai.
- Toota: `DESIGN.md` kehta tha ki har failed transcript padha gaya. Sach ye hai ki summaries padhi gayi, to line badal di.

**Step 3: README aur report**
- Kiya: `docs/REPORT.md` (1 page, owner ke ideas aur shabd) aur naya chhota README: ek vaakya, ek chart, result ki table, ek command, limits, licence.
- Kyun: padhne wale ke paas 1-2 minute hote hain. README ke number `docs/RESULTS.md` se alag hue to ek test fail hoga.
- Toota: Windows par naye clone mein chhe ke chhe saved patches toot jaate, kyunki git line endings badal deta hai. `.gitattributes` mein ek line jodi, aur ek test.

**Step 4: naya clone**
- Kiya: GitHub se khaali folder mein clone karke README ki commands ajnabi ki tarah chalayi (AI runner wali command chhod kar). Install, image, grade (84.37) aur saare tests chale: 167 passed, 1 skipped. Bina cache ke bani image par bhi 84.37 aaya.
- Kyun: apne laptop par sab chalta hai, kyunki sab pehle se laga hua hai. Naye clone se hi pata chalta hai ki doosre ke paas chalega ya nahi.
- Toota: README ki build ne laptop par `preflight-billing` image ka ID badal diya (`986c664b` se `c00a5992`), aur purani ID wali image hat gayi. Andar ki layers wahi hain (31 Dec, 12:29 ki), isliye scores par asar nahi.

**Step 5: public hone se pehle ki jaanch**
- Kiya: git history ke saare 439 file versions aur commit messages mein keys, tokens, passwords, mail, phone aur laptop ke folder dhoonde. Asli kuch nahi mila; jo mila wo app ka namuna data ya tests ke banaye hue naam hain. App ka MIT licence asli project jaisa hai.
- Kyun: repo public hote hi poori purani history bhi sabko dikhti hai, sirf aaj ki files nahi.
- Toota: kuch nahi. Kuch faisle project owner ke hain: apne code ka licence, kaun se papers padhe, aur kaun si planning files dikhani hain.
