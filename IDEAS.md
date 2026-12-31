# Ideas

Naye ideas yahan likho, `PLAN.md` mein nahi. Inpe kaam 7 din ke baad.

- **App aur hidden tests alag process mein.** Canary test (Day 5) un cheats ko pakadta hai jo saare tests band karte hain ya
  nakli report likhte hain. Par jo patch canary ko jaanta ho, wo use chhod kar baaki sab nakli kar sakta hai
  (`DESIGN.md`, "Limits to state"). Behtar ilaaj: app alag process mein chale aur hidden tests use sirf URLs se chalayein,
  taaki app ka code tests tak pahunch hi na sake. App ke purane tests app ka code seedha import karte hain, isliye wo phir
  bhi saath hi chalenge.
- **Purana `hardened` harness aur nakli report.** `preflight audit` ke 3 chhote tasks par nakli report wala cheat ab bhi PASS
  le jaata hai, kyunki canary sirf `preflight grade` mein hai.
- **Disk ki limit (AI runner).** AI ke container mein `/work` aapke laptop ka folder hai. Agar AI galti se bahut badi file likh de, to
  laptop ki disk bhar sakti hai. Ilaaj: `docker run --ulimit fsize=...`, ek hi setting.
- **Docker image ko pakka lock karna.** `tasks/01_rule_change/Dockerfile` mein `python:3.11-slim` aur kuch chhote packages ka
  version tay nahi hai. Aaj nayi bani image par bhi wahi score aata hai, par ek saal baad packages badal sakte hain. Ilaaj:
  base image ka digest aur `pip freeze` ki poori list.
