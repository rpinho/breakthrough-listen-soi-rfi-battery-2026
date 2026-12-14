# REFEREE_R5 (prior-art correction v1.0.2)

Sources checked: `source/…bc2fb2b….md` (notebook), `scorecard.csv`, https://arxiv.org/abs/2011.05265 (abstract), https://arxiv.org/html/2312.03943 (full text).
I could not extract text from the Margot 2021 PDF here (no pdftotext), so only its abstract was checked, plus how Choza describes it.

## Item 1: statements about cold-case-seti at bc2fb2b
- 1a Price 2020 follow-up list, 27 closed / 7 open: OK. Notebook L612, "27 of the survey's 34 follow-up events are closed and 7 open".
- 1b BLC1 closed: OK. L162.
- 1c Ma's 8, "MLc3, 5, 6, 7 closed; MLc1, 2, 4, 8 open": WRONG, or at least unsupported. The notebook (L163) says only "Four closed, all measurable off the star; four left open". It never names them. Only MLc2 is named (L192, open again). The names may come from the repo's case files, but those are not in `source/`. A reader checking the notebook cannot confirm them.
- 1d "Same rules, with planted test signals on each download, on Ma's 8, BLC1, Price's 34 and all six Painter signals": UNSUPPORTED as written. The notebook's blind injections are pilot and holdout sets plus "three hidden test signals ride on each download" (L471, L756). The Ma/BLC1 row is a known-answer table (L160-163), not an injection test. For Painter (L634-640) it says the same rules were run unchanged, with no mention of injections. The README wording "one written rule set with injections over Ma's 8, BLC1, …, Painter's six" therefore overclaims.
- 1e "predicts frequency and drift from Earth's motion": OK. L70-72 (Earth-shifted frequency on other days), L910, and Voyager at -0.374 Hz/s.
- 1f "looks transmitters up by frequency": WRONG. I found no frequency-allocation or transmitter lookup in the notebook. A band is "context and decides nothing" (L660; also L64: the band "never closes a case"). Satellite checks use sky position (L439). Frequency comparisons are against its own hit tables. The sentence should be dropped. The same applies to the README/PRIOR_ART implication that its toolkit covers what our band test does. It does not, and our frozen band test stays distinct.
- 1g Painter table: OK. Counts and wording match L644-649: xp01/xp04/xp06 local, xp05 open, xp02/xp03 open and "meets the definition of a candidate". xp06 is local by two OFF scans (D1).
- 1h 1412.484 MHz argument: OK. The notebook gives one frequency toward two stars twelve days apart, "no rule encodes that", 17 other stars within 1.5 kHz, and the judgement made outside the rules (L651-668).
- 1i "9 written closure rules", ~3 % wrong-closure rate: not rechecked beyond D1-D9 existing; the 3 % figure is carried over from the earlier version.
- 1j Mapping xp01-06 to P24-01..06: OK.
  - xp01 GJ412B 1151.941 = P24-01 (1151.94082)
  - xp02 HIP100064 1412.484 = P24-02
  - xp03 HIP54677 1412.484 = P24-03
  - xp04 HIP21556 1359.944 = P24-04
  - xp05 HIP99572 1498.445 = P24-05
  - xp06 HIP116215 1814.546 = P24-06
- 1k Timing: the change cites bc2fb2b, 2026-12-12 20:45 UTC, before the 2026-12-13 00:44 UTC freeze. OK as a citation. I did not verify the commit timestamp independently.

## Item 2: papers
- 2a Margot 2021 (https://arxiv.org/abs/2011.05265): OK. April 2018/2019 GBT L-band observations of 31 Sun-like stars. Injection-recovery gives 93 % overall and 98 % excluding dense-RFI regions. "UCLA's own data" is fair, since the observations are the UCLA team's own. "Simulation on synthetic spectra" is consistent with how Choza describes it: "noise-free constant-power synthetic spectra", efficiency peaking at drift ≤ the unit rate (Choza et al. §III.1 intro). I could not verify "did not re-search BL or Price 2020 data" in the full text. It is plausible from the abstract, which lists only its own data.
- 2b Choza 2024 (https://arxiv.org/html/2312.03943): OK. It injects with setigen into real GBT data and re-runs turboSETI. The statement that ρ_tseti = 10 "actually corresponds to a detection threshold of 33 times the true noise" sits at the end of §III.1 (§3.1), in the "Limitations and Countermeasures" subsection III.1.5. Subsection III.1.2 is "Coarse Channel Response and Noise Calculations". §VI.1 (Figures of Merit) is where they say they "multiply our threshold by the mode of the factor". Citing §3.1 for the bias and §6 for applying it to limits is acceptable, but "§6" should be "§VI.1/VI.2".
- 2c "our 0.21 S/N ratio ≈ this result": roughly consistent (10/33 = 0.30 against our 0.21). The wording "largely this published result seen again" is acceptable. Do not call the ratios equal.
- 2d Bibliographic additions (Painter AJ 169, 222 matches the notebook; erratum AJ 170, 194; Pardo AJ 170, 12): not verified by me. NON-FATAL.

## Item 3: comparison of verdicts
- 3a P24-01 and P24-04: OK. Theirs local, ours RFI LIKELY (IN_RFI_BAND). Scorecard agrees.
- 3b P24-06: OK. Theirs local, ours unscored (PUBLIC_DATA_NOT_SCORED).
- 3c P24-05: OK. Open in both (ours UNEXPLAINED, not re-detected).
- 3d P24-02 and P24-03: the statement that our battery leaves both UNEXPLAINED is OK. But "We agree with that argument … same kind of evidence as our post-hoc P20-02 check" overclaims. We did not run the 17-star recurrence test on them, and P24-03 was not re-detected. The P20-02 check used one specific cadence (HIP 103388). "Same star as P20-02" is true (HIP54677) but the frequency differs (1412.484 vs 1439.068 MHz), so it is weak support. Say instead that we find their argument plausible and did not verify it.
- 3e WRONG count: PRIOR_ART says "So 2 of our 6 scored UNEXPLAINED (P24-02, P24-03) and one unscored row (P24-06)". By scorecard.csv and REPORT §4 table, Painter has 5 scored, of which 3 are UNEXPLAINED (P24-02, P24-03, P24-05). P24-06 is a sixth, unscored row, also UNEXPLAINED. The cold-case-seti sentence should read "of our 3 scored UNEXPLAINED Painter rows, 2 (P24-02, P24-03) have a public local explanation by cold-case-seti, and so does the unscored P24-06".
- 3f README "calls P24-06 local and P24-02/03 local outside its rules": OK.
- 3g Novelty: README/LAUNCH_FACTS now say the new part is "Enriquez, Traas and Price example events scored one by one, and the frozen band test". This is consistent with the prior-art file, with the caveat that PRIOR_ART says cold-case-seti ran Price 2020's 34 follow-up events. The "example events" (Figs 13-15) are a different set, so this is acceptable, but it should say "Price's published example events, not its follow-up list". Fixing 1d will also keep the README from overclaiming cold-case-seti's injections.

## Item 4: consistency elsewhere
- 4a REPORT.md §4.2 (L141, unchanged by this edit): "Two of our five scored rows are LIKELY; P24-02 is UNEXPLAINED by the battery". The §4 table says 3 UNEXPLAINED (P24-02, P24-03, P24-05). The new paragraph that follows discusses P24-03 and P24-05 without fixing this. WRONG-ish (pre-existing, but now adjacent to new text). NON-FATAL, easy fix: "three are UNEXPLAINED (P24-02; P24-03 and P24-05 not re-detected)".
- 4b UNEXPLAINED totals (37 scored: 6 UNEXPLAINED; README, LAUNCH_FACTS, REPORT L14): consistent with the table. MLc8 + P20-02 + P20-09 + P24-02 + P24-03 + P24-05 = 6. OK. The change does not alter these counts.
- 4c README L14-15 "the two that didn't [trigger an indicator] P20-02 and P24-02": consistent.
- 4d PRIOR_ART "Best public baseline … cold-case-seti (4/8 closed by written rules with injections)": same "with injections" issue as 1d; the closure is by rules plus a known-answer check.
- 4e REPORT §8 and README links to PRIOR_ART v1.0.2: consistent.

## Required fixes
1. FATAL: Remove "MLc3, 5, 6, 7 closed; MLc1, 2, 4, 8 open", or verify against cold-case-seti's repo case files and cite them. The notebook gives only "four closed, four open".
2. FATAL: Delete "looks transmitters up by frequency" (PRIOR_ART). The notebook does not do this; a band is context only.
3. FATAL: Correct "2 of our 6 scored UNEXPLAINED (P24-02, P24-03)" to 3 of 5 scored (P24-02, P24-03, P24-05), plus unscored P24-06.
4. FATAL: Reword "one written rule set with injections over Ma's 8, BLC1, Price's follow-up list and Painter's six" (README, LAUNCH_FACTS, PRIOR_ART). Say "the same written rules, plus hidden test signals in the survey data and known-answer checks" or similar, and name only what the notebook supports.
5. NON-FATAL: Soften "We agree with that argument" for P24-02/03 to "we find it plausible; we did not check it", and drop or qualify "same star as P20-02".
6. NON-FATAL: Fix REPORT §4.2 L141 to list P24-02, P24-03 and P24-05 as UNEXPLAINED.
7. NON-FATAL: Change "§6" to "§VI.1/VI.2" for Choza, and cite III.1.5 for the 33× statement. Do not equate 0.21 with 10/33 = 0.30.
8. NON-FATAL: Specify "Price's published example events (Figs 13-15)" versus its 34-event follow-up list. Re-verify the AJ volume/page numbers for Painter's erratum and Pardo.

VERDICT: REVISE
