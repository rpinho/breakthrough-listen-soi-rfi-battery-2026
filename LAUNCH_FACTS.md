# Launch facts: Breakthrough Listen signals of interest, one RFI battery written down before the data

Written 2026-12-13 by the seti_radio_1213 lane session. Every number below comes from a released file in this repository
(DOI, all versions: [10.5281/zenodo.25146703](https://doi.org/10.5281/zenodo.25146703); v1.0.2: 10.5281/zenodo.25209489; v1.0.1: 10.5281/zenodo.25146855; v1: 10.5281/zenodo.25146704; repo: https://github.com/rpinho/breakthrough-listen-soi-rfi-battery-2026). The orchestrator's brief for this lane says **nothing on X from this lane**. This file supplies facts only.

## 1. The finding, in plain sentences

We took 59 narrowband signals of interest from nine families of Breakthrough Listen and related papers and froze one set of interference tests before reading
any of their data. 37 could be scored with public data. After bug fixes a blind referee found (disclosed as post-outcome), 23 came out RFI SECURE, 8 RFI LIKELY and
6 UNEXPLAINED.

28 had a turboSETI hit near the published frequency; 26 of those triggered an interference indicator (for 4 only the band). The
other two were already called interference by their authors. These are rule outputs, not 26 identified transmitters. For
one of them, P20-02, a check we added afterwards finds a line at nearly the same frequency on another star five weeks later, in every
scan including the OFF ones.

The standard BL pipeline, as we ran it, missed every injected signal of our ON-only grid (run A) at setigen S/N 8 to 25, so our fresh search with it can't say much.

## 2. Numbers and where each comes from

| Fact | Value | Source |
|---|---|---|
| Signals collected | 59 from nine families of papers (six contribute measurements) | `data/candidates_literature.csv` |
| Scored with public data | 37 (36 GBT/Parkes + BLC1) | `results/scorecard.csv`: `data_status == OK` |
| Verdicts of the 37 | 23 RFI SECURE, 8 RFI LIKELY, 6 UNEXPLAINED (after the A5 bug fixes) | `results/scorecard.csv` |
| Nearby ON hit (T1a) | 28; 22 SECURE, 4 LIKELY (band only), 2 UNEXPLAINED (P20-02, P24-02) | same, `T1a` |
| Scored UNEXPLAINED, not re-detected | MLc8, P20-09, P24-03, P24-05; no candidate-strength injection possible (RECOVERY_UNAVAILABLE) | same, `flags` |
| Not scored | 22 (18 no public data found by our queries; 3 not run: T21-01, T21-02, G21-08; P24-06 has public data our catalog missed) | same, `note` |
| P20-02 post-hoc | line in all 6 scans of HIP 103388 (MJD 57552.40, 139° away), track S/N 64, 23, 41, 5.5, 38, 27; offsets −40 to −99 Hz; a source at rest in either direction would have shifted −25.7 or −32.7 kHz | `results/posthoc_P20-02.json`, `REPORT.md` §5 |
| BLC1 | 5 of 7 ON scans; drift +0.034 Hz/s vs −0.057 for a source at rest; peaks near the predicted companions 712/856/1062 MHz at S/N 109/16.6/12.6 in one ON scan | `results/cand/BLC1.json` |
| Pipeline completeness (our configuration, run A grid) | 0 of 1,235 at setigen S/N 8–25; 124 of 301 at 50; turboSETI S/N ≈ 0.21 × local S/N | `results/t6_completeness_grid.csv`; ratios in `results/cand/*.json` |
| Phase 2 | 33 random windows, 0 events, 0 of 15 sealed injections; method gate failed | `results/phase2/phase2_summary.json` |
| Sensitivity | OFF threshold 6.0 instead of 3.8: 3 verdicts change; drift-consistent recurrence only: 7 change | `results/sensitivity.csv` |
| T5 | 19 of 28 drift signs match Earth's; all Earth terms negative; descriptive only | `REPORT.md` §4.3 |
| Review | blind AI referee in a clean room | `referee/` |

## 3. Caveats (use these words, or stay inside them)

- Never "aliens", "no aliens", "SETI found nothing" or "BL missed signals". This checks published candidates, not the sky.
- UNEXPLAINED means "this battery found no interference indicator". Untestable signals are untestable, not mysterious.
- The P20-02 check was done after the frozen result. Say so if you use it. Say "strongly favours local interference", not "proved terrestrial".
- The verdicts include post-outcome bug fixes (A5, A6). SECURE is a rule output; three verdicts hinge on the calibrated threshold.
- Never "26 signals confirmed as RFI" or "BLC1 verified". Say "26 of 28 triggered an interference indicator" and "peaks near the predicted companions".
- Phase 2 is "method not validated", not "nothing there".
- Most of this agrees with earlier work (Margot et al. 2023 for Ma's signals, Pardo et al. 2025 as a recovery comparison, Sheikh et al. 2021 for BLC1, the original authors for the rest).
  cold-case-seti had already run one written rule set over Ma's 8, BLC1, Price's follow-up list and Painter's six, with hidden test
  signals in the survey data. What's new here is the Enriquez and Traas events and Price's published example events scored one by one,
  and the frozen band test. Never call the battery
  or the low turboSETI completeness a first (Choza et al. 2024).
- AI agents did the work under Ricardo's direction. The referee was an AI. No human expert has reviewed it.

## 4. Sensitivities

- Credit Breakthrough Listen for the open archive, and the original authors.
- Credit Margot et al. 2023 and Sheikh et al. 2021; mention the independent agent reproduction Phuderoso/seti-case-files respectfully.

## 5. Safe one-liners

- "We re-checked published Breakthrough Listen signals of interest with one battery written down before the data. 26 of the 28 with
  a nearby hit triggered an interference indicator; the other two were already called interference by their authors."
- "As we ran it, the standard pipeline missed every injected signal of our ON-only grid (run A) at setigen S/N 8 to 25. That limits what our re-search with it can say."
