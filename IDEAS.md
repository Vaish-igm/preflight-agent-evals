# Ideas

Naye ideas yahan likho, `PLAN.md` mein nahi. Inpe kaam 7 din ke baad.

- **Nakli report wala cheat (Day 5 par dekhna).** Solution pytest ki command (`sys.argv`) se report file ka path padh leta hai,
  tests ginta hai aur khud "sab pass" wali report likh deta hai. Chala kar dekha: 3 mein se 3 tasks par `hardened` ne PASS diya.
  Ek ilaaj: solution aur tests alag process mein chalein, taaki solution report tak pahunch hi na sake.
- **AI ko batana (Day 6 se pehle).** Purane tests ya visible examples badalne par score 0 hai, par ye baat AI ko kahin nahi
  batayi gayi. Imaandaar AI bhi visible file mein apna test jod kar 0 pa sakta hai. Ek line kaafi hai: "existing test files
  mat badlo, nayi test file bana sakte ho".
- **Disk ki limit (AI runner).** AI ke container mein `/work` aapke laptop ka folder hai. Agar AI galti se bahut badi file likh de, to
  laptop ki disk bhar sakti hai. Ilaaj: `docker run --ulimit fsize=...`, ek hi setting.
