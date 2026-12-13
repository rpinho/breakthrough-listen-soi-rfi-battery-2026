# PRIOR_ART (step 0), checked 2026-12-13 UTC; corrected after referee round 1

Search: arXiv/ADS papers 2017–2026, GitHub (recently updated: "Breakthrough Listen", turboSETI, BLC1,
ML_GBT_SETI, "signals of interest", technosignature candidates), Zenodo, blogs. "Not found" is a search limit,
not proof of absence.

## Papers
- **Margot et al. 2023, AJ 166, 206** (arXiv:2308.02712). Closest published prior art for the Ma 2023 SOIs. Their
  UCLA pipeline recovered 5 of 8 (MLc3, 4, 5, 7, 8) without ML and classed all five as RFI (OFF-scan presence or
  a common interferer). They report errors in Ma's MJDs and drift-rate signs. Their pipeline's injection
  recovery is 94–98.7 %; a BL-style pipeline (51-spectrum sums + turboSETI tree search) recovered ~5.7 %.
  Not covered: MLc1, 2, 6; satellite/band matching; Doppler sign as a test; BLC1; Enriquez/Price/Traas events.
- **Margot et al. 2021, AJ 161, 55**: independent re-search of BL data with injection-recovery; turboSETI
  efficiency falls with drift rate. No event-by-event re-check.
- **Painter et al. 2024/25** (arXiv:2412.05786; github.com/UCBerkeleySETI/pickles): 6,630 GBT cadences,
  kurtosis ON/OFF cuts + non-zero drift; recovers earlier candidates except MLc1 (kurtosis) and MLc4/5
  (excluded RFI bands). Its §V.5 also compares the eight GBT Price 2020 example events (three recovered at Level 2,
  the five misses discussed) and uses other pointing directions to call its own candidates interference. No
  end-to-end injection-recovery in the candidates' own windows. (Corrected after referee round 1.)
- **Smith et al. 2021 / Sheikh et al. 2021, Nature Astronomy 5, 1148 / 1153**: BLC1 is an intermodulation product
  of local oscillator-related interferers with dozens of look-alikes. One signal, analysed by hand.
- **Ma et al. 2023, Nature Astronomy 7, 492** (arXiv:2301.12670; github.com/PetchMa/ML_GBT_SETI): source of the 8
  SOIs; the paper itself reports re-observations in May 2022 that did not re-detect them.
- **Choza et al. 2024, AJ 167, 10** (arXiv:2312.03943): turboSETI injection-recovery with setigen; §§6–7 quantify
  a coarse-channel response bias in turboSETI S/N and discuss a correction. A close precedent for our completeness finding.
- **Brzycki et al. 2022, setigen**: injection tool.
- **Pardo et al. 2025** (arXiv:2505.03927): anomaly detection on ~1e11 spectrograms; no survivor. Its Table 2 revisits
  all eight Ma signals as a recovery comparison (two failed cross-correlation, three in noisy bands, three missed the
  visual selection), without a physical disposition of each. (Corrected after referee round 1.)
- **Sheikh et al. 2019** (maximum drift rates), **Li et al. 2023** (drift-rate distributions): physical drift
  bounds, not applied as a test to published SOIs.
- Enriquez 2017 / Price 2020 / Traas 2021 events: Franz 2022 refines Traas; Margot 2021 re-searches Price data;
  Painter et al. §V.5 compares the eight GBT Price examples. We found no event-by-event re-check of the Enriquez
  2017 or Traas 2021 events.

## Recent public projects (mostly agent-built, Dec 2026)
- **Phuderoso/seti-case-files** (2026-12-09): an AI agent reproduced the 8 Ma SOIs with turboSETI/blimpy/setigen.
  MLc1, MLc2 not reproduced (MLc2 likely RFI); six reproduced and explained as RFI (1 MHz and 27.65 kHz combs,
  OFF hits, neighbouring cadences). Flags the Ma Table 1 drift-sign issue. BLC1 announced next. Pre-registration
  was a local hash only (their README). Not covered: Enriquez/Price/Traas, band matching, Earth-drift model.
- **luizpersechini/cold-case-seti** (coldcaseseti.org, active 2026-12-11): reopened 1,457 hits Price 2020 discarded,
  9 written closure rules, ~3 % wrong-closure rate on planted signals, Voyager 1 positive control, closes BLC1.
  Not covered: the published-SOI list as such, frequency databases, Doppler sign test.
- **Robby955/seti-blind-recovery** (2026-12-09): 1,792 blind injections in GBT data; at equal false alarms
  turboSETI 54.2 %, a reranker 62.9 %, a template bank 66.5 %. Recovery benchmark only.
- Ryan-Clinton/SignalSearchYoke (Zenodo 24709150), benskamps/seti-hunter, mpetyx/theoxenia (Zenodo 23489303),
  w4gon79/backyard-seti, zachtheyek/ml-blc1, leandrorizk/GBT_Candidates_Explorer.

## Best public method and what we add
- Best public baseline for the Ma SOIs: Margot 2023 (5/8 RFI) and Phuderoso (6/8 RFI). We re-measure their
  signals with BL's standard turboSETI pipeline and compare where our verdicts agree (REPORT §4); this is not a reproduction of
  their methods.
- What this lane can add: one battery committed to git before candidate data (a local history, not a public
  timestamped registration), applied the same way across selected families (Ma, BLC1, survey event tables), including the Enriquez/Price/Traas events one by one;
  allocated-band matching; Earth-motion drift model and Doppler sign test; other-target recurrence as a
  formal test; injection-recovery inside the battery reported next to each verdict.
- To re-check at the end: Phuderoso and cold-case-seti (they are moving fast), Painter, any 2026 paper.
