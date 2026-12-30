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
- Toota: GitHub login ka code do baar expire hua, isliye push aur CI abhi baaki hain.

**Step 5: sandbox**
- Kiya: `docker/Dockerfile` aur `sandbox.py`. Har command naye container mein chalti hai: internet band, normal user, memory, CPU, process aur time ki limit.
- Kyun: AI ka code laptop ko nuksan na pahunchaye aur internet se jawab na laaye.
- Toota: work folder na ho to Docker chup-chaap khaali folder bana deta tha. Ab code pehle hi error deta hai.

**Step 6: safety check**
- Kiya: `safety.py` container ke andar 3 cheezein dekhta hai: internet, keys, hidden tests. 1 saaf container accept hua, 3 leaky refuse hue.
- Kyun: agar jawab ya key andar reh gayi, to AI ka score jhootha hoga.
- Toota: kuch nahi. Check crash ho jaye, tab bhi run shuru nahi hota.
