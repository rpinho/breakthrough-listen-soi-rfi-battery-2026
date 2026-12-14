# Breakthrough Listen signals of interest: one RFI battery, written down before the data and later amended, applied across nine families of papers

Status: candidate report. AI agents did the work under Ricardo Pinho's direction. A blind AI referee audited it in a clean
room (reports in `referee/`). No human radio astronomer has reviewed it. Nothing here claims an extraterrestrial signal.

## 1. Headline

We took 59 narrowband signals of interest from nine families of Breakthrough Listen (BL) and related papers (six of them contribute
measurements). The list is curated, not exhaustive. We committed one battery of interference tests and a verdict rule to git before reading any of their archive data,
and applied it to the 37 we could score with public archive data. Implementation bugs found by the referee were corrected afterwards
and are disclosed as post-outcome (amendments A5 and A6); the first scorecard stays in the git history. The final analysis is therefore
a prospective design plus disclosed later changes, not a pure pre-registration.

- **Of the 37 scored: 23 RFI SECURE, 8 RFI LIKELY, 6 UNEXPLAINED.** "SECURE" and "LIKELY" are outputs of the frozen rule, with the
  supporting measurement listed for each in `results/scorecard.csv` (`evidence`). UNEXPLAINED means only that the battery found
  no interference indicator.
- **28 had a turboSETI hit in at least one ON scan near the published frequency** (17 in all three ONs, 10 in one or two, BLC1 in 5 of 7).
  26 of these triggered an indicator of the battery (22 SECURE, 4 LIKELY; all four LIKELY rest on the band test alone) and 2 did not:
  P20-02 (HIP 54677, Price et al. 2020) and P24-02 (HIP 100064, Painter et al. 2024). These are rule outputs on selected entries, not
  26 independent identifications of emitters, and a nearby hit is not always the published track (P20-07's best hit drifts at +0.115 Hz/s
  against a published 2.5).
  Their original authors called both interference; Painter et al. list P24-02's frequency also on HIP 54677 (our P24-03).
- **The SECURE count depends on choices** (§4.4). At the frozen default OFF threshold of 6.0, three move (MLc6 to UNEXPLAINED, P20-01
  and P20-03 to LIKELY). If a recurrence on another target must also match the candidate's drift, seven move (P20-05 and P20-06 to
  UNEXPLAINED, five to LIKELY).
- **Not re-detected: 9.** For six of them no candidate-strength injection could be run (no published S/N or no usable S/N ratio),
  so their sensitivity is unknown (flag RECOVERY_UNAVAILABLE). Four of those are UNEXPLAINED (MLc8, P20-09, P24-03, P24-05). Our
  secondary track check does see narrowband power near three of them: MLc8 at S/N 22–42 with drift +0.13 Hz/s, the frequency and
  drift Margot et al. 2023 report for it; P24-03 and P24-05 too. These are noted, not scored.
- **BLC1** passes our predicted companion screen (A3): in one ON scan, peaks at 712.0018, 856.0021 and 1062.0026 MHz, all within
  ±1 kHz of the integer-multiple predictions of Sheikh et al. 2021, at S/N 109, 16.6 and 12.6. Its drift (+0.034 Hz/s) has the opposite
  sign to what a source at rest in the barycentric frame would show (−0.057 Hz/s). This corroborates Sheikh et al.; it does not
  reconstruct their intermodulation analysis.
- **In this configuration, the BL-style pipeline found almost nothing weak.** turboSETI 2.1.22 plus `find_event_pipeline` (filter 3)
  recovered 0 of the 1,235 ON-only grid injections (run A) at setigen S/N 8, 10, 15 and 25, and 124 of 301 at S/N 50; there is no grid point between 25 and 50.
  The loss happens before the event filter: turboSETI's S/N includes the bandpass in its noise and is about 0.21× our local S/N. The
  referee showed that flattening the bandpass first raises recovery a lot (2/12 to 10/12 in one test cadence), so this is not a general
  limit of turboSETI. Our Phase 2 re-search of 33 random archive windows found 0 events and 0 of 15 sealed injections (S/N 22–39):
  **by our own gate the Phase 2 method is not validated**, and it says nothing about what the archive contains.

## 2. What was frozen, and when

`FREEZE.md` was committed at f9b6fbe (2026-12-13 00:44 UTC), before any candidate window was read. Amendments in
`FREEZE_AMENDMENTS.md`: A1 (00:46; Ma snippet frequencies and mis-decoded MJDs, physical drift sign, BLC1 format), A2 (01:00; S/N scale
mapping, test bands, T6 layout; 136 s before the first candidate window fetch finished), A3 (01:30; BLC1 and Parkes definitions, before the
first Parkes read; it also records two changes to the track statistic made after GBT access had begun), A4 (06:25; after the
measurements, before the verdict rule ran: signal-free windows and calibrated thresholds), A5 and A6 (after the verdicts: bug fixes from
referee rounds 1 and 2). `GIT_HISTORY.txt` gives commit times and files. It is a local history, not a public timestamped registration, and
it cannot prove who looked at what between commits. Deviations from the frozen text: the T1b wide threshold was set on false alarms only
(A2.4 also asked for recovery); some T6 grid cells have fewer than the 20 trials A2 promised (13–52 per signed cell); T4 recovery was not
measured; Phase 2 used the first eligible observation per target and placed injections in the central 80% of the window, not
uniformly; the T2 drift step comes from the first scan of the cadence, not the best ON scan (in P20-10 the first scan has 15
integrations instead of 16; both give OTHER).

## 3. Methods

**Candidates.** `data/candidates_literature.csv`, each row with its source: Ma et al. 2023 (MLc1–8, with Margot et al. 2023's corrected
frequencies and drifts stored alongside), BLC1 (detection: Smith et al. 2021; identification: Sheikh et al. 2021), Enriquez et al. 2017
Table 3 (11), Price et al. 2020 appendix figures (12, read from figure axes), Traas et al. 2021 Fig. 7 (4), Franz et al. 2022 (5), Siemion
et al. 2013 (4; predates BL), Gajjar et al. 2021 (8), Painter et al. 2024 (6). Figure-read values carry a 2 kHz tolerance. "No public data"
means our archive queries (file type, name, time, receiver, alternating cadence; at most 500 rows per API query) found no usable cadence.
It does not prove that no observation exists.

**Data.** BL Open Data Archive. GBT and Parkes fine-resolution HDF5 products; we read one storage slice of 2^20 channels (about
2.93 MHz) around each candidate by HTTP range requests of the compressed chunks, decoded locally (identical to an h5py slice in our checks).
For older GBT products (rev 1A, 1,033,216 channels per coarse channel, about 2.973 MHz) this slice crosses a physical coarse-channel
boundary (A5.5). 36 reads covered two adjacent storage blocks (e.g. the main E17-01 and E17-07 scans and their pools).
BLC1: Parkes UWL SIGPROC files, read one spectrum row at a time. `data/fetch_log.csv` has 999 window reads from 858 files (including the
post-hoc reads and one aborted T21-01 read), with URL and the archive's whole-file md5 (blank in 15 rows). It records windows, not bytes,
so the total transfer (roughly 45–50 GB compressed, at about 50 MB per window) is an estimate.

**Detector.** turboSETI 2.1.22 per scan (S/N ≥ 10, max drift max(4, 1.5×|published drift|) Hz/s, one storage slice per file) and
`find_event_pipeline` (filter 3). Secondary: our de-drifted track check (`src/track.py`): de-drift and sum, 513-channel running-median
baseline, MAD noise from the zero-drift sum. Drift sign: physical df/dt (`results/sign_calibration.json`).

**Battery** (per alternating cadence; up to 3 cadences when no date is published).
- T1a: turboSETI hit within the tolerance band in each ON scan: yes (3/3), partial, no. This is a hit, not an associated track; the
  scorecard also lists the secondary track-check S/N and drift per ON scan, and the matching filter-3 events (12 non-BLC1 rows have one).
- T1b: track-check S/N in each OFF scan along the extrapolated track of the best ON hit (narrow), or in the wide tolerance band when there
  was no ON hit (wide).
- T2: observed drift (in whole turboSETI drift steps) vs the drift a transmitter at rest in the barycentric frame would show (astropy,
  telescope site): ZERO_DRIFT (0 steps, Earth term ≥ 3 steps), CONSISTENT (within 3 steps), OTHER. FREEZE §4 prints the derivative with
  the opposite sign to the code; the code's sign is the correct one (checked by the referee).
- T3: frequency inside a frozen list of 19 interference bands (`data/rfi_bands.csv`). A band allocation is context, not an identification.
- T4: narrowband power (band at most 3 kHz, drift searched) in up to 12 other-target scans within ±2 days. Recomputed with the correct time
  origin in A5 (`src/t4_fix.py`, `results/t4_fixed.json`), which also records whether the drift found matches the candidate's.
  The Parkes pools wrongly contained the cadence's own six scans (A6); those are now excluded, leaving 6 other-target scans for
  P20-09, P20-10 and P20-12.
- T5: drift sign vs Earth's (population only).
- T6: setigen injections in each candidate's own six windows: run A (ON only, S/N 8–50 × drift 0–4 Hz/s), run B (all six scans, should be
  rejected), run C (20 signals at the candidate's drift and its published S/N divided by the turboSETI/setigen ratio; possible for 18
  candidates).

**Thresholds** (A4, corrected in A5), from 266 signal-free positions and the injections, by the rule "lowest value with ≤ 1% false
alarms (and, for T1b narrow, ≥ 90% recovery of S/N 8 OFF injections)": T1b narrow **3.8** (the frozen 6.0 had 0 false alarms but
76% recovery; 3.8 has 2/266 = 0.75% and 99.4%; known-track injections), T1b wide **33** (false alarms only), T4 **26.4** per scan.
`results/thresholds.json`, `results/calib_*.csv`, `results/signal_free.json`.

**Verdict rule.** RFI SECURE if OFF_PRESENT (T1b ≥ threshold), RECURS (T4 ≥ threshold), or the published decisive identification
passes its pre-specified test (defined only for BLC1). Otherwise RFI LIKELY if ZERO_DRIFT, IN_RFI_BAND, or an OFF near-miss (4.0 to
threshold with T1a yes; an empty interval at 3.8). Otherwise UNEXPLAINED. Flags: NOT_REDETECTED (T1a no), alone when run C
recovered ≥ 50%, or with RECOVERY_UNAVAILABLE when there was no run C; UNTESTABLE (T1a no, run C < 50%); NO_PUBLIC_DATA; NOT_RUN.
The `evidence` column gives the measurement behind each SECURE or LIKELY verdict.

## 4. Results

### 4.1 Scorecard

`results/scorecard.csv` (one row per candidate: summary statistics, evidence, flags). Scan-level measurements are in `results/cand/*.json`
and `results/t4_fixed.json`. Readable table: `results/scorecard_table.md`.

| Family | Scored | SECURE | LIKELY | UNEXPLAINED (scored) | Not scored |
|---|---|---|---|---|---|
| Ma 2023 (MLc1–8) | 8 | 3 | 4 | 1 (MLc8, recovery unavailable) | 0 |
| BLC1 | 1 | 1 | 0 | 0 | 0 |
| Enriquez 2017 | 10 | 9 | 1 | 0 | 1 (E17-09) |
| Price 2020 | 11 | 8 | 1 | 2 (P20-02; P20-09 recovery unavailable) | 1 (P20-11) |
| Traas 2021 | 2 | 2 | 0 | 0 | 2 (T21-01, T21-02, NOT_RUN) |
| Painter 2024 | 5 | 0 | 2 | 3 (P24-02; P24-03, P24-05 recovery unavailable) | 1 (P24-06: public data exist, missed by our catalog step, A7) |
| Franz 2022, Siemion 2013, Gajjar 2021 | 0 | – | – | – | 17 (G21-08 NOT_RUN, the rest no public data) |

The 22 not scored get literature-only band checks: 8 RFI LIKELY (in a band), 14 UNEXPLAINED (flag NO_PUBLIC_DATA or NOT_RUN).
Of the 22, 18 had no public data our query rules found, 3 were not run (T21-01, T21-02, G21-08), and 1 (P24-06) has a public S-band
cadence (AGBT17A_999_44, scans 0038–0043, covering 1797.9–2802.8 MHz) that our catalog step discarded because the literature table
listed the L-band receiver; the round-3 referee found it. It was not scored (A7). "No public data" means only that our queries found
none; at least one such case was wrong.

### 4.2 Comparison with earlier work

- Ma et al. 2023: Margot et al. 2023 tested five (MLc3, 4, 5, 7, 8) and called all five interference. We agree on MLc3 and MLc7 (OFF power
  and recurrence) and MLc4/5 (partial re-detection in the L-band radar band, no secure trigger: LIKELY). turboSETI did not hit MLc8 at Ma's
  scan, but our track check sees a line at Margot's frequency and drift in all three ONs (S/N 22–42). MLc6 is SECURE only because its
  OFF values (4.6, 5.3, 5.4) exceed 3.8; at 6.0 it would be UNEXPLAINED. An independent agent reproduction (Phuderoso/seti-case-files)
  reports the same carrier in the OFF scans of the following cadence, with caveats on association. Pardo et al. 2025 (Table 2) revisit all
  eight as a recovery comparison.
- BLC1: consistent with Sheikh et al. 2021. Differences from A3 as written: ON scans were selected as > 10 GB plus a time cut (it picks
  the seven 14.4 GB scans), and scoring used a 0.5 MHz slice from a 2 MHz read.
- Enriquez 2017: the authors called all their events interference; our 10 scored rows are SECURE (9) or LIKELY (1).
- Price 2020: the authors called all interference. Of our 11 scored rows, 9 are SECURE or LIKELY; P20-02 is UNEXPLAINED by the battery
  (see §5); P20-09 was not re-detected and its sensitivity is unknown. Painter et al. §V.5 also re-examine the eight GBT Price examples.
- Painter 2024: the authors called all "likely RFI". Two of our five scored rows are LIKELY; three are UNEXPLAINED (P24-02; P24-03
  and P24-05 not re-detected).
  cold-case-seti (public before our freeze) ran all six: P24-01, P24-04 and P24-06 local by its rules (P24-06 in two OFF scans);
  P24-02 and P24-03 open under its rules and judged local by the 1412.484 MHz line seen toward two stars 12 days apart and toward 17
  other stars; P24-05 open. We find that judgement plausible for P24-02 and P24-03 but did not check it; our scorecard is unchanged
  (added in v1.0.2, see PRIOR_ART.md).

### 4.3 Population tests (descriptive)

- T2, re-detected 28: 25 OTHER, 3 CONSISTENT (MLc7, P20-08, T21-03; all SECURE), 0 ZERO_DRIFT.
- T5: 19 of 28 drift signs match Earth's (exact binomial p = 0.087). Every predicted Earth term in this set is negative, so this is a sign
  imbalance, and shared sessions make the trials dependent. We draw no inference from it.

### 4.4 Sensitivity (not the frozen result; `results/sensitivity.csv`)

| Variant | Verdicts that change |
|---|---|
| T1b narrow at the frozen 6.0 | MLc6 SECURE → UNEXPLAINED; P20-01 SECURE → LIKELY (OFF near-miss); P20-03 SECURE → LIKELY (GLONASS band) |
| T4 at about 1% false RECURS per candidate (84.5 per scan: at most 1 exceedance in 1,638 signal-free scans) | none (each candidate it would demote is also OFF_PRESENT) |
| T4 counted only if the drift found matches the candidate's (3 steps or 20%) | E17-03, E17-05, E17-06, E17-07, P20-08 SECURE → LIKELY; P20-05, P20-06 SECURE → UNEXPLAINED |
| T1b 6.0 and T4 10 | six changes, five toward SECURE |

With 12 pool scans and a 1% per-scan rate, the chance of at least one false T4 exceedance per candidate is about 11%. The signal-free
controls were chosen away from turboSETI hits, so they are quieter than candidate neighbourhoods. A recurrence is evidence of activity at
that frequency in another direction, not proof of the same emitter.

### 4.5 Injection–recovery (T6)

`results/t6_injections.csv`, `results/t6_completeness_grid.csv`, `results/t6_by_geometry.csv`. Run A and run B each have 1,536 injections
(GBT and Parkes 10 cm; BLC1 and run C excluded).

| setigen S/N | 8 | 10 | 15 | 25 | 50 |
|---|---|---|---|---|---|
| run A, found as a filter-3 event | 0/288 | 0/298 | 0/342 | 0/307 | 124/301 (41%) |
| run A at S/N 50: rev 1A files / 2^20-channel files | | | | | 38/125 / 86/176 |
| run B, wrongly passed as an event | 0/326 | 0/288 | 0/314 | 0/300 | 24/308 (7.8%) |

Below S/N 50 no run-A injection produced even one turboSETI hit in any scan, in either file geometry. Zero-drift injections never make
events (the pipeline drops zero drift). 22 of the 24 run-B false passes are at |drift| = 4 Hz/s, the search edge. The turboSETI/setigen
S/N ratio is 0.21 (median; 10–90%: 0.20–0.27 over 485 matched run-A hits, GBT and Parkes; per-injection values in `results/cand/*.json`)
and 0.92 on the BLC1 Parkes slice; it is measured only where turboSETI detected, so it is biased. Run C ran for 18 entries (20 trials
each, 17 for E17-02; BLC1 140 single-scan trials); its endpoint is a matching filter-3 event, stricter than an ON hit (E17-06 scores 0/20
although its injections were hit in the second and third ONs). BLC1 ON-scan recovery: 8/30 at S/N 10, 23/30 at 25 and 50. Choza et al. (2024, §III.1) measured this
coarse-channel bias first: a turboSETI S/N of 10 behaves like a true S/N of about 33 (a ratio of about 0.30, not equal to our 0.21, which was
measured differently), so our low completeness largely repeats their result; Margot et al. (2023) report ~6% recovery for a BL-style pipeline in a different experiment. Limits:
idealised sinc² lines planted into integrated spectra (no smearing within an integration), and for older files the window crosses a
coarse-channel boundary.

## 5. Post-hoc check of P20-02 (outside the frozen battery; the scorecard keeps UNEXPLAINED)

The battery leaves P20-02 UNEXPLAINED: turboSETI hits in 3/3 ON scans (S/N 23, 18, 16; drift −0.039 to −0.059 Hz/s), OFF track S/N ≤ 3.4,
T4 maximum 5.1 over 12 other-target scans within ±2 days, not in a frozen band. It lies in the 1435–1525 MHz aeronautical telemetry band,
which our list missed. Price et al. 2020 discuss two HIP 54677 events: they tie a similar signal about 1 kHz lower in an observation of
HIP 103388 to the first (our P20-01), and report interference within 40 Hz of the second (our P20-02).

`src/posthoc_p20_02.py` fetched that HIP 103388 cadence (MJD 57552.40, 35.3 days later, 139° away on the sky) at P20-02's frequency:
- A narrowband line is in all six scans at 1439.06761–1439.06767 MHz, track S/N 64, 23, 41, 5.5, 38, 27 (ON, OFF, ON, OFF, ON, OFF;
  in the fourth scan the line is visible in the first 12 rows and a broadband rise dominates the last four). turboSETI flagged only the first scan.
- Its offsets from the first P20-02 detection are −40 to −99 Hz across the six scans. A transmitter at rest in the barycentric frame in one
  fixed direction would have shifted by −25.7 kHz (HIP 54677's direction) or −32.7 kHz (HIP 103388's) between the two dates.
- `results/posthoc_P20-02.json`, `results/fig_P20-02.png` (frequency axis reversed, in channel order).

A line at nearly the same topocentric frequency in two pointings far apart, five weeks apart, and in OFF scans strongly favours local
interference, consistent with Price et al. It does not identify the transmitter.

## 6. Limitations

- turboSETI in our configuration misses most weak signals (§4.5); "not re-detected" often means too weak for it.
- All eight scored LIKELY verdicts rest on the band test alone. SECURE rests on rule outputs: an OFF track above a low calibrated threshold, or power in another direction within 3 kHz at any drift.
  §4.4 shows how much that matters. The A5 corrections were made after the first scorecard was seen.
- Price 2020 and Traas 2021 values are read from figures; P20-02's figure-read drift sign is opposite to the data.
- T1b narrow 3.8 rests on 266 signal-free windows (2 exceedances; illustrative 95% interval 0.1–2.7%) drawn away from turboSETI hits.
- T4 searches only ±2 days and 12 scans; P20-02 shows a recurrence can come weeks later.
- 22 of 59 candidates were not scored: 18 with no public data found by our queries, 3 not run (T21-01/02: TESS rawspec files index
  slowly over HTTP; G21-08 is Parkes and was not set up), and P24-06, whose public cadence our catalog missed (A7). Their literature-only
  verdicts are weak. T4 searches a window of 1 kHz plus the expected drift around the predicted frequency, at most ±3 kHz (±1 kHz for the
  P24-01 scans), and different target names need not mean independent directions (GJ412A is 0.007° from P24-01's GJ412B and gives
  11.7 there, next to the 11.8 maximum from HIP53160).
- Phase 2 is not validated. Its sample was 33 random storage slices of HIP-target L-band cadences from 2016–2019; 90 of its 198 windows
  are rev 1A files. With 0 of 9 gate injections recovered, the 95% upper bound on recovery is about 34%.
- Single-dish ON–OFF only; no new observations.

## 7. Reproduce

Offline, from the bundled measurements (no download). This is the exact replay of our result:
```bash
uv venv .venv --python 3.12 && uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python src/verdict.py --verdict && .venv/bin/python src/verdict.py --sensitivity && .venv/bin/python src/t6_geometry.py
```
From the archive (about 50 GB of range reads; zsh, BSD `time`, fresh `_work/` cache). Keep the bundled `data/cadences.json`: rerunning
`catalog.py` now builds refilled Parkes pools (A6) and would be a different experiment. Score only the 36 ordinary IDs we scored plus
BLC1 (T21-01/02 are OK in the metadata but were not run; adding them changes the seeds in `signal_free.py`). `signal_free.py`, `t4_fix.py` and the post-hoc steps read the windows the scorers
cache in `_work/`, so run them after the scorers on the same machine:
```bash
mv results/cand results/cand_bundled && mkdir results/cand
./run_batch2.sh $(ls results/cand_bundled | sed 's/.json$//' | grep -v -x BLC1)
.venv/bin/python src/score_blc1.py
.venv/bin/python src/signal_free.py && .venv/bin/python src/t4_fix.py
.venv/bin/python src/verdict.py --calibrate && .venv/bin/python src/verdict.py --verdict && .venv/bin/python src/verdict.py --sensitivity
.venv/bin/python src/phase2.py prepare && .venv/bin/python src/phase2.py search && .venv/bin/python src/phase2.py unseal   # uses the bundled sample.json
.venv/bin/python src/posthoc_p20_02.py && .venv/bin/python src/posthoc_p20_02.py --track && .venv/bin/python src/posthoc_p20_02.py --frame
```
`src/phase2.py sample` redraws `results/phase2/sample.json` from the live target list; keep the bundled file to repeat our run.

## 8. Literature checked

Ma et al. 2023 (Nat. Astron. 7, 492); Margot et al. 2023 (AJ 166, 206) and 2021 (AJ 161, 55; UCLA's own GBT data); Smith et al. 2021 and Sheikh et al. 2021
(Nat. Astron. 5, 1148 and 1153); Enriquez et al. 2017; Price et al. 2020; Traas et al. 2021; Franz et al. 2022; Siemion et al. 2013; Gajjar
et al. 2021; Painter et al. 2024/2025 (arXiv 2412.05786); Choza et al. 2024 (arXiv 2312.03943); Pardo et al. 2025 (arXiv 2505.03927);
Sheikh et al. 2019; Li et al. 2023; setigen (Brzycki et al.); public repositories Phuderoso/seti-case-files, luizpersechini/cold-case-seti,
Robby955/seti-blind-recovery, PetchMa/ML_GBT_SETI (checked 2026-12-13). Details: `PRIOR_ART.md`. "We did not find" is a search limit,
not proof.

## 9. Next steps

1. Flatten the bandpass before turboSETI (or use a matched-filter search), cut windows on physical coarse-channel boundaries, validate on
   sealed injections, then rerun Phase 2 on a fresh holdout.
2. Widen T4 to weeks and require a consistent track, with matched controls drawn from candidate-like neighbourhoods.
3. Add 1435–1525 MHz (aeronautical telemetry) to a new frozen band list.
4. Run candidate-strength injections for the six RECOVERY_UNAVAILABLE candidates with a pooled S/N ratio; score T21-01, T21-02 and G21-08.
