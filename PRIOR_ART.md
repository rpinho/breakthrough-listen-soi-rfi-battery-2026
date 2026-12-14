# PRIOR_ART (step 0), checked 2026-12-13 UTC; corrected after referee round 1 and again 2026-12-14 (v1.0.2: cold-case-seti scope,
# Margot 2021, Choza 2024)

Search: arXiv/ADS papers 2017–2026, GitHub (recently updated: "Breakthrough Listen", turboSETI, BLC1,
ML_GBT_SETI, "signals of interest", technosignature candidates), Zenodo, blogs. "Not found" is a search limit,
not proof of absence.

## Papers
- **Margot et al. 2023, AJ 166, 206** (arXiv:2308.02712). Closest published prior art for the Ma 2023 SOIs. Their
  UCLA pipeline recovered 5 of 8 (MLc3, 4, 5, 7, 8) without ML and classed all five as RFI (OFF-scan presence or
  a common interferer). They report errors in Ma's MJDs and drift-rate signs. Their pipeline's injection
  recovery is 94–98.7 %; a BL-style pipeline (51-spectrum sums + turboSETI tree search) recovered ~5.7 %.
  Not covered: MLc1, 2, 6; satellite/band matching; Doppler sign as a test; BLC1; Enriquez/Price/Traas events.
- **Margot et al. 2021, AJ 161, 55** (arXiv:2011.05265): a search of UCLA's own 2018–2019 GBT L-band data on 31 Sun-like stars, with
  injection-recovery on the UCLA pipeline (93–98 %). Its comparison with BL's tree search is a simulation on synthetic spectra, where
  turboSETI's efficiency falls with drift rate. It did not re-search BL or Price 2020 data. (Corrected 2026-12-14; v1 misdescribed it.)
- **Painter et al. 2024/25** (arXiv:2412.05786; AJ 169, 222, 2025, erratum AJ 170, 194; github.com/UCBerkeleySETI/pickles): 6,630 GBT cadences,
  kurtosis ON/OFF cuts + non-zero drift; recovers earlier candidates except MLc1 (kurtosis) and MLc4/5
  (excluded RFI bands). Its §V.5 also compares the eight GBT Price 2020 example events (three recovered at Level 2,
  the five misses discussed) and uses other pointing directions to call its own candidates interference. No
  end-to-end injection-recovery in the candidates' own windows. (Corrected after referee round 1.)
- **Smith et al. 2021 / Sheikh et al. 2021, Nature Astronomy 5, 1148 / 1153**: BLC1 is an intermodulation product
  of local oscillator-related interferers with dozens of look-alikes. One signal, analysed by hand.
- **Ma et al. 2023, Nature Astronomy 7, 492** (arXiv:2301.12670; github.com/PetchMa/ML_GBT_SETI): source of the 8
  SOIs; the paper itself reports re-observations in May 2022 that did not re-detect them.
- **Choza et al. 2024, AJ 167, 10** (arXiv:2312.03943): turboSETI injection-recovery with setigen. §III.1 finds that turboSETI's noise
  estimate is biased by the coarse-channel response (III.1.2), so a turboSETI S/N of 10 behaves like a true S/N of about 33, a factor of
  about 3.3 (III.1.5); §VI.1 applies that correction to their limits. Our finding that turboSETI S/N is about 0.21 of local S/N (their
  factor implies about 0.30; the two are not equal and were measured differently), and our low completeness at setigen
  S/N 8–25, are largely this published result seen again in our configuration. (Credit strengthened 2026-12-14.)
- **Brzycki et al. 2022, setigen**: injection tool.
- **Pardo et al. 2025** (arXiv:2505.03927; AJ 170, 12): anomaly detection on ~1e11 spectrograms; no survivor. Its Table 2 revisits
  all eight Ma signals as a recovery comparison (two failed cross-correlation, three in noisy bands, three missed the
  visual selection), without a physical disposition of each. (Corrected after referee round 1.)
- **Sheikh et al. 2019** (maximum drift rates), **Li et al. 2023** (drift-rate distributions): physical drift
  bounds, not applied as a test to published SOIs.
- Enriquez 2017 / Price 2020 / Traas 2021 events: Franz 2022 refines Traas; Painter et al. §V.5 compares the eight GBT Price
  examples; cold-case-seti (below) ran Price 2020's 34 follow-up events. We found no event-by-event re-check of the Enriquez 2017 or
  Traas 2021 events.

## Recent public projects (mostly agent-built, Dec 2026)
- **Phuderoso/seti-case-files** (2026-12-09): an AI agent reproduced the 8 Ma SOIs with turboSETI/blimpy/setigen.
  MLc1, MLc2 not reproduced (MLc2 likely RFI); six reproduced and explained as RFI (1 MHz and 27.65 kHz combs,
  OFF hits, neighbouring cadences). Flags the Ma Table 1 drift-sign issue. BLC1 announced next. Pre-registration
  was a local hash only (their README). Not covered: Enriquez/Price/Traas, band matching, Earth-drift model.
- **luizpersechini/cold-case-seti** (coldcaseseti.org): reopened 1,457 hits Price 2020 discarded, with 9 written closure rules, a
  ~3 % wrong-closure rate on planted signals and a Voyager 1 positive control. Before our freeze (its `docs/notebook.md` at commit
  bc2fb2b, 2026-12-12 20:45 UTC) it had already run the same written rules on Ma's 8 signals and BLC1 as known-answer checks (BLC1
  closed; four of Ma's 8 closed, four open), on Price 2020's 34 follow-up events (27 closed, 7 open) and, unchanged, on all six Painter
  et al. signals; its blind tests are hidden test signals added to the survey downloads. It also uses Earth's motion to predict
  frequencies and drifts. It treats a frequency band as context only, so our frozen band test is a different test. Our v1 said it had
  not covered the published signals; that was wrong. (Corrected 2026-12-14.)
  Painter signals, theirs against ours: P24-01 (GJ412B) local by their other-stars rule, our RFI LIKELY (band); P24-04 (HIP21556)
  local, our LIKELY (band); P24-06 (HIP116215) local, seen in two OFF scans, which we did not score because our catalog step missed
  its public data (A7); P24-05 (HIP99572) open in both; P24-02 (HIP100064) and P24-03 (HIP54677), both at 1412.484 MHz, are open
  under their rules ("meets the definition of a candidate"), and they judge them local outside the rules because one frequency
  toward two stars 12 days apart can't come from a transmitter at either star, and the hit tables show a line within 1.5 kHz toward
  17 other stars. Our battery also leaves both UNEXPLAINED (P24-03 not re-detected). We find their argument plausible but did not check
  it ourselves. So, of our three UNEXPLAINED Painter rows (P24-02, P24-03, P24-05), two (P24-02, P24-03) already had a public local
  explanation, as did the unscored P24-06; P24-05 is open in both. These are 2 of our 6 scored UNEXPLAINED.
- **Robby955/seti-blind-recovery** (2026-12-09): 1,792 blind injections in GBT data; at equal false alarms
  turboSETI 54.2 %, a reranker 62.9 %, a template bank 66.5 %. Recovery benchmark only.
- Ryan-Clinton/SignalSearchYoke (Zenodo 24709150), benskamps/seti-hunter, mpetyx/theoxenia (Zenodo 23489303),
  w4gon79/backyard-seti, zachtheyek/ml-blc1, leandrorizk/GBT_Candidates_Explorer.

## Best public method and what we add
- Best public baseline for the Ma SOIs: Margot 2023 (5/8 RFI), Phuderoso (6/8 RFI) and cold-case-seti (4/8 closed by written rules,
  as a known-answer check). We re-measure their
  signals with BL's standard turboSETI pipeline and compare where our verdicts agree (REPORT §4); this is not a reproduction of
  their methods.
- What this lane adds: one battery committed to git before candidate data (a local history, not a public timestamped
  registration), scored one by one on the Enriquez 2017 and Traas 2021 events and Price 2020's published example events (including Parkes; a
  different set from Price's 34-event follow-up list), with allocated-band matching as a frozen test. One written rule set over Ma's 8,
  BLC1, Price's follow-up list and Painter's six already existed (cold-case-seti), with hidden test signals and Earth-motion
  predictions; the low turboSETI completeness is largely
  Choza et al. 2024.
- To re-check at the end: Phuderoso and cold-case-seti (they are moving fast), Painter, any 2026 paper.
