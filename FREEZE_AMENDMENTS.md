# FREEZE amendments

## A1 (2026-12-13, pre-outcome: no candidate window read yet)
Facts from the literature that the frozen text did not anticipate:
1. Ma et al. 2023's published frequencies are centres of ~11.6 kHz ML snippets, not signal frequencies, and
   7 of 8 published MJDs mis-decode the filename's seconds field as a day fraction (Margot et al. 2023;
   confirmed against the PetchMa/ML_GBT_SETI snippet file for MLc1). So for Ma SOIs:
   - the cadence is matched by scan ID (`guppi_<MJD>_<sec>_<target>_<scan>`), not by the published MJD;
   - the T1a match window is the snippet (published centre ± 5.8 kHz) widened by the published |drift| × 300 s;
   - the reference frequency for T1b/T3/T4 is our own re-detected frequency if T1a = yes, else the snippet centre.
2. Drift sign: Ma and Margot report opposite signs for the same signals. Our T2/T5 use the physical sign
   (df/dt > 0 means frequency rises with time). turboSETI's reported sign is calibrated with planted signals of
   known physical sign before any candidate is scored (`results/sign_calibration.json`).
3. BLC1 data are SIGPROC filterbank files (Parkes UWL, BLPDR, 3.81 Hz × 16.78 s), not chunked HDF5. The window is
   read by one HTTP range request per spectrum row. Its cadence is ~30 min ON / ~5 min OFF, not ABACAD, so T1
   for BLC1 uses each ON/OFF pair of 2019-04-29 as published (Sheikh et al. 2021 Supp. Table 1), with
   `find_event_pipeline` replaced by the track check on the OFF scans (T1b).

## A2 (2026-12-13, pre-outcome: no candidate window read yet)
Written after the cadence matching (`data/cadences.json`, archive metadata only) and the sign calibration on a
non-candidate window (`results/sign_calibration.json`).
1. **S/N scales.** turboSETI's S/N divides by the standard deviation of the whole coarse-channel spectrum
   (5–95 % clipped), so the bandpass shape enters the noise: a setigen S/N 40 signal (noise measured locally,
   bandpass removed) comes out at turboSETI S/N ≈ 10–11 in a mid-band S-band coarse channel. The T6 grid stays
   in setigen-local S/N. Every recovered injection also records turboSETI's S/N, and the per-candidate check
   "recovery at its own published S/N" plants at setigen S/N = published S/N / r, where r is the median
   (turboSETI S/N ÷ planted S/N) of that candidate's own grid injections. Published S/N for Ma (an ML S/N) is
   treated the same way; this is approximate and says so.
2. **Candidates without an exact MJD** (Price 2020, Traas 2021, Painter 2024 integer MJDs): every ABACAD cadence
   of that target in that band on that day (or in the archive, if no date), at most 3. T1a = yes if any one
   cadence re-detects; the other tests use the re-detecting cadence (or the first, if none).
3. **T1a match window** per ON scan k: published frequency ± (f_tol + |published drift| × (300 s + |t_k − t_anchor|)),
   covering both drift signs; f_tol = 5.8 kHz for Ma (snippet), 1 kHz for Enriquez (table), 2 kHz for
   figure-read values. turboSETI frequencies are at the scan start (checked in the sign calibration), so tracks
   are extrapolated as f(t) = f_hit + drift × (t − t_scanstart).
4. **T1b reference track**: the highest-S/N re-detected hit in an ON scan, with its drift held fixed. If there is
   no re-detection, T1b uses the T1a window with drift searched over ±max_drift ("wide mode"), and its
   threshold is set separately from the signal-free windows for wide mode by the same FREEZE rule (≥ 90 %
   recovery, ≤ 1 % false alarms).
5. **T4 wording fix.** The frozen text garbled the band. Band = reference frequency ± min(3 kHz, 1 kHz + |drift| ×
   |Δt|), Δt = time between the scans' mid-times, drift searched over ±max_drift, RECURS if track S/N ≥ 10. The
   3 kHz cap makes the test conservative (a fast-drifting signal can leave the band). Its false-alarm rate is
   measured on the signal-free windows with the same band; if it is above 1 % at S/N 10 the threshold rises to
   the lowest value with ≤ 1 %. In practice the pool is the 12 nearest other-target scans of the same session
   (all within ±0.1 d).
6. **T6 layout.** To keep run time sane, each injection run plants 40 signals at once into a candidate's six
   windows (≥ 20 kHz apart, central 80 % of each coarse channel, ≥ 20 kHz from the DC bin and ≥ 50 kHz from the
   candidate). Per candidate: run A (ON-only grid), run B (all-six grid), run C (20 signals at the candidate's
   drift and mapped S/N). Pooled over ~35 candidates this gives ≥ 20 per grid cell. Signal-free windows: 6
   random positions per candidate with no turboSETI hit within ±5 kHz in any of its six scans.
7. **Scope of Phase 1 data.** 35 GBT candidates have archive cadences. Parkes candidates (BLC1, Price 10 cm,
   Gajjar B2) are handled separately (SIGPROC/Parkes products). Franz 2022, Siemion 2013 and most Gajjar 2021
   targets have no matching archive scan: NO_PUBLIC_DATA, literature-only tests. The Phase 1 transfer is
   estimated at ~20–25 GB of 2.9 MHz windows (never whole files).

## A3 (2026-12-13, pre-outcome for all Parkes candidates: no Parkes candidate window read yet)
1. **Implementation note (applies to all candidates, made before any T1b/T4 value was looked at).** The track
   check computes the bandpass baseline (513-channel running median) and the robust noise once per scan window
   from the zero-drift sum and reuses them for every trial drift (the bandpass does not depend on drift). The
   setigen injection is done on a ±4000-channel slice around each signal (identical placement, checked).
   The E17-06 test runs before these changes were stopped and discarded.
2. **BLC1 (Parkes UWL, blc03 node, SIGPROC .fil).** Scans: the ProxCen_S scans of 2019-04-29 ≥ 14 GB (≈30 min)
   as ON, and each 1421-490_S scan between them as OFF. Window: ±0.2 MHz around 982.002571 MHz, read by one
   range request per spectrum row. Detector: turboSETI per scan (max_drift 4 Hz/s, S/N 10), as on GBT.
   - T1a: re-detected in how many of the ON scans (within ±2 kHz of 982.0024–982.0028 MHz).
   - T1b: track check (narrow mode, reference = highest-S/N ON hit) in every OFF scan of the day.
   - T4: every other-target scan of 2019-04-29 in blc03 (e.g. 1934-638, J1644-4559) at most 12, same rule.
   - Published decisive identification (section 5): Sheikh et al. 2021 relate BLC1 to companions at integer
     multiples of 2.000004 MHz: ~712, ~856 and ~1062 MHz. Predicted: 982.002571 − 135×2.000004 = 712.00203,
     − 63×2.000004 = 856.00232, + 40×2.000004 = 1062.00273 MHz. We call the identification REPRODUCED if, in
     at least one BLC1 ON scan that re-detects BLC1, at least two of the three companions show a narrowband
     track with S/N ≥ 10 within ±1 kHz of the prediction, drift searched over ±4 Hz/s.
3. **Price 2020 Parkes 10 cm candidates.** Parkes BL products name ON and OFF scans with the same target and
   `_S_`/`_R_` suffixes, so a cadence is six consecutive scans alternating S, R. No date is published, so per A2.2
   the first three such cadences of the target whose band contains the frequency are used.

## A4 (2026-12-13, after the measurements and threshold calibration, BEFORE the verdict rule was applied)
Nothing here was chosen after looking at a candidate's T1b, T4 or companion value. The calibration step
(`src/verdict.py --calibrate`) reads only signal-free windows and injections.
1. **Signal-free windows redrawn (bug fix).** The scorer's own signal-free step drew its 6 positions after the
   ~86 injection positions, at ≥ 30 kHz from all of them, and so found no room in nearly every 2.9 MHz window
   (0 positions for 35 of 36 GBT/Parkes candidates). `src/signal_free.py` redraws them from the cached,
   un-injected windows (no new downloads): 6 positions per cadence (fewer where hits crowd the window),
   ≥ 50 kHz from the candidate, no turboSETI hit within ±5 kHz in any of the six scans, ≥ 30 kHz apart,
   central 80 % of the coarse channel, ≥ 20 kHz from the DC bin, drift drawn from the T6 grid, seed
   20261213 + 1000·(candidate index) + cadence. 260 GBT/Parkes positions; with BLC1's own 6 → 266.
2. **Sample definitions.** T1b compares a candidate's three OFF scans and calls OFF_PRESENT if any exceeds the
   threshold, so one false-alarm sample = the maximum over the OFF scans of a position (narrow: reference
   track from the first ON scan, fixed drift; wide: the candidate's own wide band, drift searched). T4 compares
   each pool scan on its own, so one sample = one scan (3 kHz band, drift searched): 1638 samples. The
   recovery sample for T1b is the narrow track S/N of each OFF scan of the S/N 8 all-six injections (run B),
   1038 samples (a conservative per-scan rate).
3. **Thresholds by the frozen rule** (lowest value with false alarms ≤ 1 % and, for T1b narrow, ≥ 90 %
   recovery). The threshold grid runs 3.0–30 in steps of 0.1 and then 30–2000 in steps of 1.
   - T1b narrow: 6.0 had 0 % false alarms but only 76 % recovery → **3.8** (99th percentile of the
     signal-free maxima 3.74).
   - T1b wide: 8.5 % false alarms at 6.0 (wide bands hold RFI) → **33**.
   - T4: 4.8 % false alarms at 10 → **25.1** per scan. With up to 12 pool scans the per-candidate false-RECURS
     rate can reach ~10 %; the report gives a sensitivity check at a per-candidate 1 % level.
4. **BLC1 implementation.** T6 positions 5 kHz apart in the 0.5 MHz slice (20 kHz did not fit), with an attempt
   cap; its signal-free positions use their own generator (seed 983) on un-injected data.
5. **Robustness changes, no effect on any value.** float32 arrays and in-place injection to stay under the
   machine's memory guard; HTTP timeouts and a watchdog that restarts a scan whose download stalls; the raw-chunk
   fetch now handles files whose chunks are not one coarse channel wide (TESS rawspec products, 78,848
   channels per chunk), by fetching the overlapping chunks and trimming to whole coarse channels.
6. **Transfer volume.** Phase 1 + Phase 2 used 992 window fetches from 851 files (198 for Phase 2), about
   45–50 GB compressed, about twice the A2.7 estimate. No whole file was downloaded.
7. **T21-01 and T21-02** (TESS S-band rawspec files) index slowly (~30 min per file over HTTP). They are scored
   with the thresholds above whenever their measurements finish; if they do not finish, they are reported as
   NOT_RUN.

## A5 (2026-12-13, AFTER the verdicts: corrections from blind referee round 1; not pre-outcome)
These fix implementation bugs the referee found. They were made after the first scorecard had been seen, so they
are disclosed as post-outcome corrections; the first scorecard is kept in the git history (commit 195834e).
1. **Drift precision (T2, T5).** turboSETI reports drifts rounded to 6 decimals on a grid of whole drift steps;
   comparing them with the unrounded step made one-step drifts look like zero (T21-03, P24-02). The observed drift is
   now converted to whole steps (round(|drift|/step)); ZERO_DRIFT needs 0 steps. Effect: T21-03 ZERO_DRIFT →
   CONSISTENT (still SECURE); P24-02 loses its only indicator (LIKELY → UNEXPLAINED).
2. **Run C missing vs failed.** Candidates without a published S/N or without a turboSETI/setigen ratio had no
   candidate-strength injection, but were flagged UNTESTABLE as if recovery had been measured below 50 %. They are now
   flagged NOT_REDETECTED;RECOVERY_UNAVAILABLE (MLc8, P20-09, P24-01, P24-03, P24-04, P24-05). The scorecard now also
   lists the secondary track-check S/N and drift in each ON scan (T1a_secondary_*).
3. **Signal-free windows.** `signal_free.py` took the first cached window of each scan, which for 36 of 260 positions was
   a window of another candidate in the same scans, and treated a missing hit file as "no hits". It now uses the window
   that contains the candidate frequency and requires its hit file (`src/cache.py`). Thresholds by the same rule:
   T1b narrow 3.8 (unchanged), T1b wide 33 (unchanged; false-alarm only, no wide recovery was measured, contrary to A2.4),
   T4 26.4 per scan (was 25.1).
4. **T4 time origin.** score.py extrapolated turboSETI's scan-start frequency from the scan's mid-time, shifting the T4
   band centre by drift × T/2 (up to ~580 Hz). `src/t4_fix.py` recomputes T4 from the cached pool windows with the start
   time as origin, and records the drift found, so association can be judged (drift_consistent: within 3 steps or 20 %
   of the reference drift). The scorecard uses the recomputed values; a drift-consistent-only variant is a sensitivity run.
5. **Older file geometry.** GBT rev 1A products have 1,033,216 channels per coarse channel; the windows were cut as 2^20
   channels, so for 18 candidates (and 90 of 198 Phase 2 windows) the window crosses a physical coarse-channel boundary.
   Measurements and injections were not rerun; claims about turboSETI completeness are limited to this configuration and
   reported per geometry (`src/t6_geometry.py`).
6. **P20-02 post-hoc frame test** recomputed for one fixed direction across both dates (archive coordinates), and the
   offsets reported for all six later scans. The Price et al. attribution is corrected in REPORT.md.
7. `catalog.py` now calls add_parkes() after defining it, so the documented command keeps the Parkes cadences.

## A6 (2026-12-13, after the verdicts: correction from blind referee round 2; not pre-outcome)
1. **Parkes T4 pools contained the cadence under test.** Parkes target names carry `_S`/`_R` suffixes, so the
   catalog's "other target" test never excluded the candidate's own target, and the Parkes branch did not exclude the
   cadence's URLs: 54 of 108 pool entries for P20-09, P20-10 and P20-12 were the six scans being tested. `t4_fix.py` now
   drops any pool scan that belongs to the cadence or to the candidate's target (with or without suffix), and
   `catalog.py` excludes them when building Parkes pools. No replacement scans were fetched: these three candidates
   are tested against the 6 genuine other-target scans left in each pool. GBT pools were not affected. The bundled
   `data/cadences.json` is the original file (with the overlapping entries); rerunning `catalog.py` now gives refilled Parkes
   pools, which were not measured.
2. Disclosed limits of the drift-consistent T4 variant: it checks only the strongest peak in each pool scan and does
   not search for a weaker peak with a consistent drift.

## A7 (2026-12-13, after the verdicts: from blind referee round 3, the final round; not pre-outcome)
1. **P24-06 has public data we missed.** The literature table lists HIP116215 (MJD 57858, 1814.546 MHz) as L-band, and `catalog.py`
   filters scans by receiver before matching the date, so it discarded a same-day GBT cadence (AGBT17A_999_44, scans 0038–0043) whose
   coverage, 1797.9–2802.8 MHz, includes the signal. It was not scored. The scorecard now gives P24-06 data_status
   PUBLIC_DATA_NOT_SCORED with a note; its literature-only verdict (UNEXPLAINED, flag NOT_RUN) is unchanged. The referee's exploratory
   peaks are not used. Unscored accounting: 18 no public data found, 3 not run, 1 missed. The bundled `data/cadences.json` is
   left as it was produced (P24-06 there is NO_MATCHING_SCAN), so the replay stays exact; the correction is applied in `src/verdict.py`.
2. Added the observed/Earth drift ratio column (`drift_ratio_obs_over_earth`) promised by A2.
3. Reproduction instructions now separate the exact replay (bundled catalog, the 36 scored ordinary IDs plus BLC1) from a rerun of
   `catalog.py`, which would build refilled Parkes pools.
