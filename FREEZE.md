# FREEZE: Breakthrough Listen signals-of-interest scorecard and re-search

Frozen 2026-12-13 (UTC) before any candidate's frequency window was read. The only data read before this
freeze was an access test: channels 1,000,000–1,001,023 (about 2800.0 MHz) of one HIP13402 GBT S-band file
(`spliced_blc0001020304050607_guppi_57661_33091_HIP13402_0011.gpuspec.0000.h5`), to check that HTTP range reads
work. No candidate frequency was within 100 MHz of that window, and no detection code was run on it.

Changes after this point go in `FREEZE_AMENDMENTS.md`, each dated and marked pre-outcome or post-outcome.

## 0. Question

For every published Breakthrough Listen (BL) radio "signal of interest" with public data, what does a fixed
battery of interference (RFI) checks say about it? And does a careful, injection-calibrated re-search of a
sample of public BL cadences turn up anything that survives the same battery?

This lane never claims an extraterrestrial signal. UNEXPLAINED means "our checks did not identify the signal
as interference", not "artificial" or "alien".

## 1. Candidate list (Phase 1)

Built from the literature only (`data/candidates_literature.csv`, with the source table for every number), before
reading data. Included: every signal a BL paper singled out for follow-up or by-eye inspection and gave
a frequency for: Ma et al. 2023 (8 SOIs), BLC1 (Smith et al. 2021; Sheikh et al. 2021), and the event tables of
Enriquez et al. 2017, Price et al. 2020, Traas et al. 2021 and any later BL/MeerKAT/COSMIC paper that lists named
candidates with public data. A candidate with no public data in the BL Open Data Archive (or a linked release)
is listed with status NO_PUBLIC_DATA and gets the literature-only tests (T3, T5 where possible).

## 2. Data

- BL Open Data Archive (`http://seti.berkeley.edu/opendata/api/query-files`), GBT/Parkes fine-resolution
  products (`.0000.h5`, about 2.79 Hz channels, 16–18 s samples; or the published release format for BLC1).
- For each candidate: the six scans of the published cadence (ON–OFF–ON–OFF–ON–OFF), matched by target name and
  MJD. A window of whole HDF5 chunks (1,048,576 channels ≈ 2.93 MHz per chunk for GBT) containing the candidate
  frequency is read by HTTP range requests. If the frequency is within 0.2 MHz of a chunk edge, the neighbouring
  chunk is read too.
- Every byte range read is logged (URL, md5 of the archive record, chunk offsets) in `data/fetch_log.csv`.

## 3. Detector (fixed)

- Primary: turboSETI 2.1.22 `FindDoppler` on each scan's window, `max_drift = max(4.0, 1.5 × |published drift|)`
  Hz/s, `snr = 10`, then `find_event_pipeline` with `filter_threshold = 3` (hits in all three ONs, none in OFFs),
  default `on_off_first = 'ON'`. This is BL's standard pipeline and default settings (rules: normal first).
- Secondary (track check, our code, `src/track.py`): for a candidate track (f0, drift) from the ON scans or the
  literature, de-drift each scan along the extrapolated track (frequency at scan mid-time = f0 + drift × Δt) and
  measure the peak S/N in a ±(|drift| × 20 s + 10 channels) band, using a robust noise estimate (median and
  1.4826 × MAD of the de-drifted spectrum, excluding the band).

## 4. The battery (per candidate)

**T1 Cadence persistence.**
- T1a: is the signal re-detected in all three ON scans (turboSETI, S/N ≥ 10, frequency within 3 kHz of the
  published value or of the published track)? Yes / partial (1–2 ONs) / no.
- T1b: track check in the three OFF scans. OFF_PRESENT if any OFF scan has track S/N ≥ 6.0 at the extrapolated
  position (a level at which our injection tests must show ≥ 90 % recovery and ≤ 1 % false alarms on
  signal-free windows; if they do not, the threshold moves to the lowest S/N that meets both, recorded as an
  amendment before T1b is read for any candidate).

**T2 Drift consistency with Earth's motion.** Compute the drift a barycentric-stationary transmitter would show,
  `ḟ_E = −f × a_los / c`, where `a_los` is the line-of-sight acceleration of the telescope relative to the solar
  system barycentre toward the target at the scan time (astropy, numerical derivative of the radial-velocity
  correction over ±60 s). Report ḟ_obs, ḟ_E and their ratio. Flags:
- ZERO_DRIFT: |ḟ_obs| below one drift step (turboSETI resolution ≈ Δf/T_obs) while |ḟ_E| ≥ 3 drift steps. RFI indicator.
- Otherwise CONSISTENT (|ḟ_obs − ḟ_E| within 3 drift steps) or OTHER (non-zero but different: allowed for a
  transmitter with its own acceleration; not an RFI indicator by itself).

**T3 Known-RFI frequency match.** Is the frequency inside a band in `data/rfi_bands.csv` (frozen with this file:
  GNSS L1/L2/L5/E1/E5/E6/B1/B3/GLONASS, Iridium, Inmarsat/Thuraya L-band downlinks, ADS-B 1090, DME/TACAN
  960–1215, L-band radars 1215–1400, GOES/NOAA/Meteor 1670–1710, SDARS 2320–2345, 2.4 GHz ISM, the GBT L- and
  S-band notch filters, and for Parkes the mobile/aviation bands below 1.2 GHz)? IN_RFI_BAND is an RFI indicator.
  It is weak alone: many such bands are wide.

**T4 Recurrence in other directions.** From the archive, take every scan of a different target with the same
  telescope and receiver within ±2 days of the candidate (at most 12 scans, nearest in time first). Run the track
  check at the candidate frequency (±3 kHz × the frequency span the candidate's drift covers in 300 s, plus
  3 kHz), with drift free in ±max_drift. RECURS if a narrowband signal with S/N ≥ 10 sits within 1 kHz of the
  candidate frequency (after drift extrapolation) in any other-target scan. RECURS is decisive: a signal seen
  in several sky directions is not from the target.

**T5 Doppler sign test.** Does the sign of ḟ_obs match the sign of ḟ_E? Reported for every candidate with a
  non-zero drift. Not used as an RFI indicator on its own (a transmitter's own acceleration can flip it); used only
  in the population summary (for RFI, signs should be roughly 50/50 and unrelated to ḟ_E; for barycentric-
  stationary sources, they should match).

**T6 Injection–recovery.** setigen 2.4.0 narrowband signals planted into the real windows of each candidate's own
  cadence, away (> 50 kHz) from the candidate:
- grid: S/N {8, 10, 15, 25, 50} × drift {0, ±0.1, ±0.5, ±1, ±2, ±4} Hz/s; planted in the three ON scans only
  (a valid "ET-like" injection) and, separately, in all six (an "RFI-like" injection);
- 20 injections per grid cell pooled over candidates;
- outputs: completeness of turboSETI + `find_event_pipeline` for ON-only injections (should pass), rejection of
  all-six injections (should be rejected), and T1b/T4 recovery rates. Also 200 signal-free random windows to set
  the track-check false-alarm rate.
- Per candidate: recovery fraction at its own published S/N and drift. If it is < 50 %, a failure to re-detect it
  (T1a = no) is reported as UNTESTABLE, not as evidence against it.

## 5. Verdict rule (per candidate)

- **RFI SECURE**: T1b OFF_PRESENT, or T4 RECURS, or a published decisive identification (e.g. the BLC1 look-alike
  family at oscillator intermodulation frequencies) that we reproduce in the public data.
- **RFI LIKELY**: none of the above, but at least one RFI indicator: ZERO_DRIFT, IN_RFI_BAND, or T1a = yes with
  an OFF track S/N between 4.0 and the T1b threshold; or the published identification exists but we cannot
  reproduce it from public data.
- **UNEXPLAINED**: no RFI indicator from our battery. Reported with the published follow-up status (for example
  "not seen again in re-observations"), which is not counted as RFI evidence.
- Status flags reported alongside: NOT_REDETECTED (T1a = no with T6 recovery ≥ 50 %), UNTESTABLE (T6 < 50 %),
  NO_PUBLIC_DATA.

## 6. Phase 2: re-search with planted signals

- Sample: GBT L-band (1.1–1.9 GHz) ABACAD cadences from the archive, 2016–2019, of HIP targets, drawn with
  `numpy.random.default_rng(20261213)` from the archive's target list. Windows: random whole chunks (2.93 MHz)
  inside 1.10–1.90 GHz. Budget: at most 10 GB transferred without asking (≈ 33 cadence-windows); a larger pull is
  asked for first.
- Each cadence-window gets, before search, a random 0 or 1 setigen injection (ON-only, S/N uniform 8–40, drift
  uniform ±4 Hz/s, frequency uniform in the window), recorded in a sealed injection list that the search code
  does not read until the search is complete.
- Search: the same turboSETI pipeline; every event that passes `filter_threshold = 3` goes through T1b, T2, T3 and
  T4 (T4 using the other cadences in the same session) and gets a verdict by section 5.
- Outputs: completeness on the planted signals; number of events by verdict; every UNEXPLAINED event with plots.
- Success criterion for the method: ≥ 80 % recovery of planted signals at S/N ≥ 15 and |drift| ≤ 2 Hz/s. If the
  method fails this, Phase 2 is reported as "method not validated" and no event is called UNEXPLAINED.

## 7. What gets reported

The scorecard CSV (one row per candidate: every test's value, the verdict, the flags), the population T5
summary, the T6 completeness table, Phase 2 results, and every amendment. Lead with what the checks show.
