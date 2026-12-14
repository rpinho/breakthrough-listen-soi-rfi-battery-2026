# REFEREE_R5 round 2 (prior-art correction v1.0.2)

Checked: `source/…bc2fb2b….md` (notebook L150-163, 612, 634-668), `scorecard.csv`, https://arxiv.org/abs/2011.05265 and https://ar5iv.labs.arxiv.org/html/2011.05265 (§6.1, §6.4, §6.8), https://arxiv.org/html/2312.03943 (§III.1.2, §III.1.5, §VI.1), https://arxiv.org/abs/2505.03927.

## 1. cold-case-seti statements (notebook at bc2fb2b)
- 1a Price 2020 follow-up list, 27 closed / 7 open: OK (L612).
- 1b BLC1 closed; Ma's 8 "four closed, four open" with no names: OK (L162-163). The MLc3/5/6/7 names are gone.
- 1c "Hidden test signals added to the survey downloads": OK (L86, L471, L756 "three hidden test signals ride on each download"). The change no longer says the Ma/BLC1 rows are injection tests; it calls them "known-answer checks". OK.
- 1d "Same written rules run unchanged on all six Painter signals": OK (L634-640).
- 1e Earth's motion used to predict frequency and drift: OK (Voyager -0.374 Hz/s, L155-160).
- 1f Frequency band is context only; our frozen band test is different: OK (L660 "a band is context and decides nothing"). The false "looks up by frequency" claim is removed.
- 1g 9 rules, ~3 % wrong-closure rate: OK (D1-D9; L1052 2.7 %, L1297-1302 ~3 %).
- 1h Painter table: OK (L644-649). xp01, xp04, xp06 local (xp06 by two OFF scans); xp05 open; xp02 and xp03 open and "meets the definition of a candidate".
- 1i 1412.484 MHz argument: OK. One frequency toward two stars 12 days apart, a line within 1.5 kHz toward 17 other stars, judged outside the rules (L651-668).
- 1j Mapping xp01-06 to P24-01..06: OK. Targets and MHz match scorecard.csv (GJ412B 1151.94, HIP100064 and HIP54677 1412.484, HIP21556 1359.944, HIP99572 1498.445, HIP116215 1814.546).
- 1k Timing (bc2fb2b, 12-12 20:45 UTC, before the freeze): OK as cited. I did not independently verify the commit timestamp.

## 2. Papers
- 2a Margot 2021 (https://ar5iv.labs.arxiv.org/html/2011.05265): OK.
  - 31 Sun-like stars, April 2018/2019 GBT L-band; injection-recovery 93 % / 98 % excluding dense RFI.
  - §6.1 compares UCLA with BL's turboSETI on noise-free synthetic chirp spectra; BL dechirping efficiency drops to ~4 %.
  - No re-search of BL or Price data: §6.1 gives only a rough analytic estimate for Price et al., and §6.8 reprocesses UCLA data.
- 2b Choza 2024 (https://arxiv.org/html/2312.03943): OK with a wording caveat.
  - §III.1.2 is the coarse-channel noise bias (mode of the factor 3.25).
  - §III.1.5 says S/N 10 corresponds to "33 times the true noise". That is the paper's wording, but it means an effective S/N of 33, a factor of ~3.3 (Fig. 19 caption: "S/N of 33 rather than 10 … off by a factor ~3.3").
  - §VI.1 applies it. §VI.2 is not verified by me.
  - Our "about 33 times the true noise (a factor of about 0.30, not equal to our 0.21)" is consistent with the paper, but "33 times" alone reads wrong to a reader. NON-FATAL.
- 2c "Largely this published result seen again": acceptable, since the 0.30 vs 0.21 difference is stated.
- 2d Bibliography: Painter AJ 169, 222 matches the notebook. I could not verify Painter erratum "AJ 170, 194" or Pardo "AJ 170, 12". arXiv lists Pardo only as "AJ accepted". NON-FATAL, but unverified citations should not ship.

## 3. Comparison with our verdicts
- 3a P24-01 and P24-04: theirs local, ours RFI LIKELY (band). OK.
- 3b P24-06: theirs local, ours unscored (A7). OK.
- 3c P24-05: open in both (ours not re-detected). OK.
- 3d P24-02 and P24-03: "open under their rules, local outside them; our battery also leaves both UNEXPLAINED; plausible, not checked". OK. No overclaim, and the P20-02 parallel is gone.
- 3e Count: "of our three UNEXPLAINED Painter rows (P24-02, P24-03, P24-05), two had a public local explanation; as did the unscored P24-06". OK against the scorecard. The trailing "These are 2 of our 6 UNEXPLAINED overall" is ambiguous. 6 is the scored count, and there are 20 UNEXPLAINED rows including unscored ones (P24-06 is one). NON-FATAL; say "of our 6 scored UNEXPLAINED".
- 3f Novelty. README, LAUNCH_FACTS and PRIOR_ART now say the new parts are the Enriquez and Traas events, Price's published example events (a different set from its 34 follow-ups), and the frozen band test. They credit cold-case-seti for the rule set, hidden test signals and Earth-motion predictions, and Choza for low completeness. OK, no overclaim.

## 4. Consistency
- 4a REPORT §4.2 L141 now lists three UNEXPLAINED Painter rows. OK.
- 4b UNEXPLAINED counts (6 of 37 scored; 4 not re-detected; T1a 2) are consistent in README, LAUNCH_FACTS and REPORT. The change touches none of them.
- 4c LAUNCH_FACTS "Never call the battery or the low turboSETI completeness a first" is consistent with PRIOR_ART. The sentence wrap is awkward, which is cosmetic.

## Round-1 required fixes
1. MLc names removed: FIXED.
2. "Looks up transmitters by frequency" removed: FIXED.
3. Count 3 of 5 scored (+ unscored P24-06): FIXED (the "2 of 6 overall" wording remains loose, see 3e).
4. "With injections" overclaim: FIXED. Now "hidden test signals in the survey data" plus "known-answer checks".
5. Softened "we agree": FIXED.
6. REPORT §4.2 line: FIXED.
7. Choza section numbers: PARTLY FIXED. §III.1 / III.1.5 are right; "§VI.1–VI.2" is only half verified; 0.30 vs 0.21 is stated. The "33 times" caveat is in 2b.
8. Example events vs follow-up list: FIXED. The Painter erratum and Pardo volume/page are still unverified.

## Required fixes
1. NON-FATAL: Remove or verify "AJ 170, 194" (Painter erratum) and "AJ 170, 12" (Pardo). arXiv gives no volume for Pardo.
2. NON-FATAL: Phrase Choza as "S/N 10 behaves like S/N ~33 (a factor ~3.3)" in PRIOR_ART, README and REPORT, instead of "33 times the true noise". Cite §VI.1 only, or verify VI.2.
3. NON-FATAL: PRIOR_ART "2 of our 6 UNEXPLAINED overall" should read "2 of our 6 scored UNEXPLAINED".

No FATAL items: nothing in the change is false as written.

VERDICT: ACCEPT
