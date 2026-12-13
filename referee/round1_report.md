# Independent referee report

## Executive assessment

**Major revision required.** The measurements are substantially more convincing than the classifications. I independently retrieved 54 archive windows covering three full cadences and all 36 comparison scans. I reproduced the primary detections, OFF statistics, Earth drifts and recurrence maxima for P20-02, MLc3 and E17-01. The released code also regenerates the published 23 SECURE, 9 LIKELY and 5 UNEXPLAINED labels. The BLC1 companion screen passes. Phase 2 failed its validation gate and supports no inference about the archive.

**The headline 27 of 28 is unsafe.** Both ZERO_DRIFT labels arise from comparing rounded one-step drifts with unrounded steps. Applying the stated strict inequality at consistent precision removes P24-02’s sole indicator. Holding the other implemented rules fixed gives **26 of 28**, with **23/8/6** among 37. All four supposedly low-recovery UNEXPLAINED non-detections lack a candidate-strength trial. Six candidates supplied controls from the wrong frequency window. A frequency coincidence alone is insufficient to establish the same emitter. The later HIP 103388 cadence strongly favors RFI for P20-02, but 218 kHz compares two different sightlines and the claimed 40 Hz bound fails across all six scans.

**The low injection recovery is real for this configuration.** In an independent six-scan test, removing a smooth bandpass raised filter-3 recovery from 2/12 to 10/12. Older data were also cut on storage boundaries that miss the physical coarse-channel boundaries. The missed injections do not establish a universal turboSETI sensitivity limit. The corrections are feasible, and the negative findings and open measurements merit preservation. I find no affirmative evidence of outcome tuning or seal leakage. The history cannot establish complete blinding.

## Audit basis

I read the protocol, amendments, manuscript, prior-art notes, history, source, runner and requirements, inspected the waterfall, and parsed all candidate records, result tables, Phase 2 products, cadence and archive metadata and fetch log. I replayed the verdict script only in an isolated copy after separate numerical checks. Its generated CSVs and thresholds match byte for byte. Audit code and logs are in `_referee_audit/`. Archive requests used HTTP 206 ranges, about 2.894 GB including index requests, with no whole-file download. I verified the other candidates from the supplied products and literature. I did not independently download Parkes or the later HIP 103388 cadence, rerun all injections, authenticate the git objects or observe the original execution.

## (a) Registration and amendments

All times below are UTC on 2026-12-13, converted from the supplied git dates. The history is a file-stat export, without complete diffs, execution logs, a public timestamp or a verifiable chain of objects.

| Record | Time | Finding |
|---|---|---|
| f9b6fbe | 00:44:36 | FREEZE and bands. REPORT §2 gives 893c453, absent from this history. The declared earlier connectivity probe was off frequency. |
| 96a2bb8 | 00:46:06 | A1 precedes both logged sign checks and the first candidate fetch. It acknowledges examining Ma snippet information. |
| e98552f | 00:54:56 | Candidate CSV and sign test committed after FREEZE and before candidate archive reads. |
| c97be67 | 01:00:00 | A2 precedes first logged E17-06 completion at 01:02:16 by 136 seconds. The 28.7 s logged duration also fits. |
| b7ac1a2 | 01:30:45 | A3 precedes first logged Parkes probe at 01:31:46. Six E17-06 cadence and seven comparison fetches had already finished. |
| ca17f9d | 06:25:17 | A4, control redraw and calibrated outputs together, after measurements. |
| 195834e | 06:35:27 | Verdict products, changes to verdict.py, nine remaining candidate JSONs including BLC1, search, seal, unseal and post-hoc products together. |

A1 and A2 are plausibly pre-outcome for archive scoring. A3 is plausibly prospective for Parkes. Its general implementation changes followed GBT access, and the claim that nobody inspected earlier statistics is unverifiable. The use of a zero-drift baseline and inclusion of the search band in the noise calculation change the frozen secondary statistic. Archive metadata, literature and snippet familiarity preclude any broader assertion of blindness. The record supports a pre-data design with amendments, not an immutable public registration of the final analysis.

**A4.** The original placement failure is real. Only E17-01 has old controls, six scan entries at one position. Redrawing from unmodified data was reasonable. In `verdict.py:31–70`, the program deserializes complete files and uses BLC1 T1a/T1b lengths for grouping. No candidate OFF, T4 or companion **amplitudes** enter the threshold optimization. The redraw additionally reads T1a references and hits. Thus the literal “only” is inaccurate, but there is no direct optimization on candidate scores. The measurements were accessible, the grid, recovery population and redraw were finalized late, and the freeze required amendment before T1b was **read**, a stronger condition than before executing the verdict. No evidence shows intentional tuning. No independent record excludes it.

The redraw has a second, material bug. `signal_free.py:18–25,45` selects the lexicographically first cached window for a scan, then treats a missing candidate-specific .dat as no hits. Comparing each position with that scan’s logged bounds containing the published frequency, **36/260** fall outside. MLc4, MLc5, P20-01 and P24-03 use the 1439 MHz window, MLc8 uses the 1351 MHz window and P24-02 uses the 1595 MHz region. For example, MLc8 controls span about 1349.93–1352.08 MHz for a 1724.97 MHz candidate. The promised hit exclusion is unreliable. Dropping these positions as a diagnostic gives 3.8, 33 and 25.8, with no label change. This does not replace a correctly matched redraw.

**Threshold decision.** On the adopted per-OFF, nominal S/N 8 recovery population, 6.0 fails and 3.8 is the first qualifying grid point. This is a defensible application of the conditional narrow rule, subject to the timing and sampling qualifications. The sensitivity disclosure is fair. At 6.0, MLc6 goes to UNEXPLAINED, P20-01 to LIKELY by near miss and P20-03 to LIKELY by band. MLc6 actually has three OFF values near 4.6, 5.3 and 5.4. The other two maxima are 4.028 and 4.119. At 3.8 the near-miss interval is empty. **Wide mode violates A2.4** because line 61 passes no recovery sample. Its 33 is FAR-only. Calling the entire analysis frozen obscures these distinctions.

## (b) Candidate audit

I checked all eight rows against [Ma Table 1 and diagnostic panels](https://arxiv.org/pdf/2301.12670) and [Margot §4.3 and comparison table](https://arxiv.org/pdf/2308.02712). Frequencies in MHz and drifts in Hz/s below reproduce the sources. Ma designated all eight for interest and reported no repeat in May 2022.

| ID | HIP | Ma frequency, drift | Margot frequency, drift and finding |
|---|---:|---|---|
| MLc1 | 13402 | 1188.539231, +1.11 | Not attempted |
| MLc2 | 118212 | 1347.862244, −0.44 | Not attempted |
| MLc3 | 62207 | 1351.625410, −0.05 | 1351.623638, +0.049, OFF |
| MLc4 | 54677 | 1372.987594, −0.11 | 1372.984455, +0.110, OFF |
| MLc5 | 54677 | 1376.988694, −0.11 | 1376.984409, +0.108, morphology and spacing with MLc4 |
| MLc6 | 56802 | 1435.940307, −0.18 | Not attempted |
| MLc7 | 13402 | 1487.482046, +0.10 | 1487.476704, −0.069, OFF |
| MLc8 | 62207 | 1724.972561, −0.126 | 1724.970630, +0.138, OFF |

All eight scan IDs occur in their selected cadences. Filename seconds divided by 86400 resolve the seven serious MJD discrepancies. For MLc5 and MLc8 the named files are later ONs at 57517.11142 and 57543.11764, while the alternate MJDs describe cadence starts. Preserve that distinction. The widened snippet search is appropriate. Alternate measurements are stored, not directly used as detection constraints. The first MLc7 ON matches 1487.476704, while the highest-S/N reference is the third ON at 1487.476571. Margot tested five and classified all five as interference. The other three were outside their chosen processing range.

I also checked **all eleven** [Enriquez Table 3 rows and discussion](https://arxiv.org/pdf/1709.03491) against the CSV and [BL event list](https://seti.berkeley.edu/lband2017/). Targets, frequencies, signed drifts and S/N agree, including HIP17147 1379.27751/−0.266, HIP66704 1380.91201/−0.134, HIP65352 1522.18102/+0.010, HIP45493 1528.46054/−0.010 and HIP7981 1621.24028/+0.660. The first eight constitute a suspicious frequency group, the next two have faint OFF counterparts and the last is consistent with local RFI. “Radar/GPS” is context, not a transmitter identification.

The two HIP54677 values and +0.039 plot labels match [Price Appendix A, Fig. 7a,b in the available PDF](https://arxiv.org/pdf/1906.07750#page=17). Its example figures are 7–9. Supply edition-specific references for 13–15. The six [Painter candidates](https://arxiv.org/html/2412.05786v1) agree in name, frequency and broad RFI assessment, including the shared 1412.48393 frequency and HIP116215’s −0.212. The BLC1 frequency and drift match [Smith](https://www.nature.com/articles/s41550-021-01479-w). Distinguish Smith’s detection from Sheikh’s identification. The BLC1 CSV MJD 58602.554 does not time the 14:43:40 scan giving 982.002571, which starts near 58602.614. Specify its provenance.

This is a curated list of 59 entries in nine families. [Siemion’s 2013 Kepler survey](https://doi.org/10.1088/0004-637X/767/1/94) predates BL. No exhaustive inclusion ledger supports “all.” Catalog matching filters file types, names, time, receiver and cadence shape and has a 500-record limit. A failed query or missing alternating cadence cannot prove absence of public observations. E17-09 and P20-11 illustrate that distinction.

## (c) Independent archive measurements

`get.py` and `parallel.py` used logged URLs and bin offsets, independent file-like HTTP access, HDF5 chunk indexes and local bitshuffle decoding. `check.py` called the installed FindDoppler directly, without bundle modules, and separately integrated tracks by indexed slices, with a 513-bin median baseline and MAD. I searched free drifts over ±4, used header coordinates and times and differentiated Astropy corrections at ±30 s. I used candidate-centered ON search intervals of 2100, 6000 and 1600 Hz respectively. I replicated the implemented T4 timing for comparison. See `finalcheck.log`. Each cell gives **independent / bundle**.

| Candidate | T1a turbo S/N in ON order | T1b fixed-track OFF S/N | T2 observed, Earth Hz/s | T4 maximum over 12 |
|---|---|---|---|---|
| P20-02 | 22.82, 18.16, 16.24 / 22.82, 18.16, 16.24 | 3.391, 2.760, 2.988 / 3.391, 2.760, 2.988 | −0.039412, −0.134416 / −0.039412, −0.134416 | 5.178 / 5.178 |
| MLc3 | 22.55, 18.76, 10.72 / 22.55, 18.76, 10.72 | 9.162, 3.451, 6.918 / 9.162, 3.451, 6.918 | +0.049265, −0.091020 / +0.049265, −0.091020 | 169.214 / 169.214 |
| E17-01 | 25.73, absent, absent / 25.73, absent, absent | 1.674, 1.404, 2.073 / 1.674, 1.404, 2.073 | −0.266032, −0.082814 / −0.266032, −0.082814 | 459.138 / 459.138 |

The reference frequencies are 1439.067720, 1351.623638 and 1379.277515 MHz. The P20-02 scan starts run from 08789 to 10836. MLc3 peaks in HIP46454 at 1351.6236155/+0.05945, E17-01 in HIP16313 at 1379.2775686/−0.25585. The latter two show persuasive nearby tracks. P20-02 does not recur above threshold in the tested pool. All three are T2 OTHER. For acceleration positive toward the source, the implementation’s **plus** sign for the derivative of the additive velocity correction is correct. FREEZE §4 prints the opposite sign. The promised drift ratios are missing.

**Classification bug.** `verdict.py:176` compares six-decimal file output against a full-precision step. T21-03 has |−0.009566| versus 0.00956648976, P24-02 +0.009853 versus 0.00985303877. Both are one grid step to the precision delivered. Neither establishes a sub-step drift. Use integer indices or compare at common precision. T21-03 becomes CONSISTENT and remains SECURE. P24-02 becomes OTHER and loses its only LIKELY trigger. Its second ON even has −0.019706. Under that correction alone T2 becomes 25 OTHER, 3 CONSISTENT, 0 ZERO_DRIFT. This is a sensitivity calculation under the stated rule, not a replacement registration.

**Association.** T1a measures presence of any sufficiently strong hit in an interval, including partial detections. Only 12 non-BLC1 scorecard rows have any matching filter-3 output. P20-07’s selected +0.115 differs markedly from the tabulated 2.506 in magnitude. Display tracks and justify identity. In `score.py` T4 extrapolates a scan-start frequency from a midpoint, shifting its center by up to 583 Hz for P20-05. Phase 2 and BLC1 use start times. T4 also accepts any drift in the band. E17-03’s maximum is −1.867 versus −0.430 Hz/s. E17-04’s peak is about 4.85 kHz from its reference. These show activity nearby. A SECURE association requires a consistent track, morphology or other evidence, with an appropriate chance-coincidence test.

## (d) BLC1

A3 asks a reasonable, simplified verification question drawn from [Sheikh Fig. 5 and accompanying analysis](https://seti.berkeley.edu/blc1/BLC1_NatAstron_arXiv_sheikh.pdf#page=11). **The JSON passes A3.** Five of seven ONs trigger. In the 13:02:35 scan the three maxima are 712.001755, 856.002110 and 1062.002617 MHz, S/N 109.14, 16.56 and 12.64, with drifts +0.0205, +0.0247 and +0.0311. At 13:47:46 all three pass again at 56.14, 58.20 and 18.50. The 712 and 856 lines alone pass in all five detections. The OFF and pool maxima are 2.69 and 4.65. The best ON drift +0.034 is opposite my Parkes prediction −0.056575 at MJD 58602.58523, agreeing with the JSON. The sign statement holds for a barycentrically stationary source at that epoch. A sky position alone does not prescribe intrinsic acceleration.

The ±1 kHz acceptance is much looser than the paper’s order-100 Hz spacing comparison. The first scan differs by about −275, −210 and −113 Hz from the fixed predictions. Referencing the simultaneous BLC1 track instead gives −124, −57 and +38 Hz. The later coherent changes add credibility. A3 never requires drift agreement, evolving spacings, matched morphology, OFF lookalikes or controls at displaced spacings. Label this “predicted companion screen reproduced.” It corroborates the paper without independently reconstructing its intermodulation analysis. Document the changed selection from ≥14 GB to >10 GB with a time cut and the 0.5 MHz scoring slice taken from a 2 MHz read. Verify the scan list against the intended schedule.

## (e) Injection recovery and detector

I reconstructed all 3,072 A/B rows from the candidate records. The following counts agree with the released fractions.

| Nominal local S/N | 8 | 10 | 15 | 25 | 50 |
|---|---:|---:|---:|---:|---:|
| ON-only filter 3 | 0/288 | 0/298 | 0/342 | 0/307 | 124/301 |
| All-six false pass | 0/326 | 0/288 | 0/314 | 0/300 | 24/308 |

All 1,235 lower-grid A injections have zero matched per-scan turbo hits. The loss precedes event filtering. There is no grid measurement between 25 and 50. Twenty of 24 B false passes have six nearby hits, and 22/24 are at |drift|=4. Examine the pipeline’s OFF coincidence interval at the search boundary. Match both frequency and slope, and subtract pre-existing hits. `score.py` currently credits any event row near the predicted start with roughly a kilohertz of tolerance. Zero-drift plants produced no events, consistent with pipeline selection. A zero-drift plant need not be fitted at exactly zero.

**Independent experiment.** `experiment.py` and `events.py` used P20-02, two frequencies per level 10, 15, 25, 40, 50, 60, drift +0.1 Hz/s, setigen sinc-squared lines of width 1.5 bins, local MAD scaling, continuous frequency across the three ONs and unplanted OFFs. I matched the resulting event table within 300 Hz of initial frequency, with plants about 159 kHz apart. See `experiment.log` and `events.log`.

* On the first raw scan, only the two 60s triggered at 11.70 and 11.30. Turning off DC blanking gave identical matches. Local row sigma times √16 divided by global clipped summed-spectrum sigma ranged from 0.126 to 0.233.
* Subtracting a 2,049-bin smoothed, upper-clipped mean spectrum and restoring a common offset reduced that global sigma from 9.59×10¹⁰ to 1.63×10¹⁰ data units. All 12 then triggered in scan one.
* Across six scans, raw filter 3 passed only both 60s. Flattened filter 3 passed 10/12, including six of eight below 50. This is a controlled demonstration of sensitivity to preprocessing, not an independently calibrated alternative detector.

The installed turboSETI 2.1.22 `search_coarse_channel` computes `comp_stats` on the time sum before its DC replacement. The median and standard deviation between the 5th and 95th percentiles retain broad bandpass structure. One genuine coarse channel with n_coarse_chan=1 is reasonable. However, [Lebofsky Table 4](https://seti.berkeley.edu/listen2019/BLdata2019.pdf#page=11) distinguishes 1,033,216-bin revision 1A from 1,048,576-bin 2A. All three archive checks have 2.835503 Hz bins and 17.986224 s samples. The authors’ block spans 2.97324 MHz, crossing a physical boundary. In the first HIP54677 scan the real spike at 1441.406250 MHz is bin 79,360, about 996 times the median summed power. The assumed center is bin 524,288. E17-01 and MLc3 spikes are at 805,376 and 651,776. DC avoidance, edge avoidance and bandpass sampling therefore fail geometrically for these older products.

Eighteen candidate cadences and 90/198 Phase 2 scan windows have this older geometry. In GBT alone the old and newer A trials recover 38/125 and 70/105 at 50, respectively, and **0/528 and 0/418** below. This supports the raw low-S/N finding even in the newer subgroup. The two groups differ in noise environment and selection. Do not ascribe the difference solely to chunk alignment.

The nominal level is S/N × local row MAD sigma / √N, a legitimate explicit reference scale. A sampled profile, channel phase, tree mismatch and local gain all affect recovered peaks. No intra-integration Doppler smearing is enabled. At 4 Hz/s a physical line shifts about 72 Hz during one integration. These are idealized injections into already integrated spectra. [Choza §§6–7](https://arxiv.org/pdf/2312.03943) already quantify a related coarse-response bias and discuss correction. [Margot §4](https://arxiv.org/pdf/2308.02712) reports 570/10,000 in a different experiment with incoherent sums and wider drift range. The two efficiencies are not interchangeable.

The conversion factor is censored by detection. For 420 matched GBT run-A ON hits I get median 0.21455 and 10th–90th percentiles 0.20382–0.27202. Across the 33 nonempty GBT cadence medians I get 0.21229 and 0.20519–0.26020. Specify the denominator for 0.20–0.25. Dividing a published ML statistic by this selected ratio does not establish equal sensitivity. The BLC1 0.9202 is also conditional, from a different slice and drift. The grid has 13–44 A and 15–52 B trials per signed cell, short of the promised minimum in some cells. T21-04 has one A plant. The first four bytes of a candidate ID seed the scorer, so several IDs share streams. T4 injection recovery is missing.

**Run C is the most serious reporting error.** `score.py` requires a published S/N and a usable ratio. `verdict.py:169–170,209–213` merges absent recovery with measured recovery below half. Of nine primary non-detections, MLc1 has 0, MLc2 and E17-10 have 1, and **six are missing**. MLc8 has no ratio. P20-09, P24-01, P24-03, P24-04 and P24-05 have no listed S/N. Thus none of the four UNEXPLAINED non-detections supports the alleged <50% observation. Report “recovery unavailable” separately. The C endpoint is itself stricter than detecting any ON hit.

MLc8’s own wide ON tracks are 21.51, 39.25 and 41.87 at 1724.970650, .970761 and .970869 MHz with +0.128, +0.138 and +0.138 Hz/s, strikingly consistent with Margot. P24-03 likewise has 18.5, 12.9 and 25.9 near +0.119. P24-05 peaks at 54.3. These are secondary findings requiring association checks. Neither the primary misses nor missing injections erase them.

## (f) P20-02 outside the scorecard

Section 5, its script and separate JSON clearly preserve the frozen UNEXPLAINED label. The image shows a strong line in the original ONs and conspicuous later OFF power near +1 kHz on a reversed frequency axis. HIP102362 is severely compromised for roughly its first 12 of 16 rows. The image alone cannot establish digital blanking. Its 5.46 maximum after searching ±400 Hz and ±4 Hz/s is weak without a matched null. Five later scans are much stronger. A coherent track across pointings is good evidence of local or other anthropogenic interference.

**The frame argument confuses two tests.** The supplied −22.734 and +22.676 km/s give 217,979 Hz for equal barycentric frequencies projected in two different directions at different dates. The hard-coded second declination −10°27′11″ differs from the archive −10.22445°. Using the archive coordinates I obtain −22.734 and +22.687 km/s, or 218,031 Hz. For one fixed direction at both dates, my shifts are **−25.72 kHz** for HIP54677 and **−32.69 kHz** for HIP103388. One compact sky source cannot simply move between these pointings. A fixed source entering through sidelobes would require one sightline. Neither calculation alone proves the emitter moves with Earth. Frequency stability across widely separated pointings, OFF visibility and interference context strongly favor RFI. Avoid identifying a particular terrestrial mechanism.

The first-to-first offset is −39.697 Hz. Relative to the first HIP54677 mid-scan peak, the six later offsets are about −40, −48, −60, −74, −85 and −99 Hz. A comparison to different points along the original drifting line is a different metric. The later range is 1439.06761468–1439.06767423 MHz. [Price Appendix A](https://arxiv.org/pdf/1906.07750#page=17) associates the roughly 1 kHz lower HIP103388 example with **panel a, P20-01**, and separately reports RFI within 40 Hz of **panel b, P20-02**. Credit the new cross-check accurately.

## (g) Phase 2

The search function opens sample metadata and prepared scans, with no access to the seal in its code path. I replayed seed 20261214 and matched presence, frequency using logged bounds, drift and strength. The supplied 33 search records contain 3,504 scan hits, zero filter-3 rows, zero events and 0/15 recoveries. Nine qualify for the ≥80% gate, requiring eight successes. Zero of nine has an exact two-sided 95% upper limit around 33.6% under independent binomial sampling. **Method not validated** is correct. It says nothing useful about prevalence.

The separation is procedural. The deterministic plaintext list, search and unseal outputs are first recorded together. The history cannot prove who opened what or when, and cached .dat reuse lacks input hashes. Preserve a pre-search commitment and input hashes, a separate timestamped search output and a fresh holdout for any retuned search. The draw uses first eligible target observations and restricted frequencies in the central 80% with a central exclusion, contrary to uniform full-window injection. The target list endpoint is live. Archive the list. The event matcher does not propagate to the event time despite its comment, and the code would still write UNEXPLAINED rows on a failed gate if events existed. Neither issue changes this empty outcome.

## (h) Statistics

I reconstructed all three calibration curves from the control and injection records. The intervals below are exact two-sided binomial 95% intervals for illustration **assuming independent trials and fixed thresholds**. Selection on these samples, reuse of scans and clustered interference impair that interpretation.

| Statistic | Empirical exceedances | Illustrative interval |
|---|---:|---:|
| Narrow ≥3.8 | 2/266 = 0.752% | 0.091–2.690% |
| Wide ≥33 | 2/260 = 0.769% | 0.093–2.751% |
| T4 ≥25.1 per scan | 16/1,638 = 0.977% | 0.559–1.581% |

The narrow 99th percentile is 3.7363. At 6, controls give zero alarms and S/N 8 OFF recovery is 788/1,038 = 75.92%. At 3.8 recovery is 1,032/1,038 = 99.42%. These are known-track injections. Reference estimation error is absent. There are 326 six-scan plants × three OFFs plus 60 BLC1 measurements. At 33 none of these narrow statistics passes, which illustrates why a separate wide recovery experiment matters. Wide FAR at 6 is 22/260 and T4 at 10 is 79/1,638. The stated ±0.6 percentage point uncertainty is roughly one nominal standard error, not validation at 1%.

The 260 controls cover 44 cadence entries, several sharing scans. BLC1 adds six positions with six OFFs and differently randomized tracks. T4 uses 1,560 cadence-scan statistics plus 78 BLC1 statistics, rather than independent other-target searches. The control selection vetoes conspicuous hits, whereas candidate environments are selected for them. All 16 upper-tail T4 controls come from Enriquez or T21-04. A null for “same signal” must include unrelated RFI at comparable occupancy. Use independent matched controls, block resampling by session and calibration on complete candidate-level maxima, including any cadence selection.

For 12 independent trials the measured per-scan FAR implies 11.11% family-wise risk, with a union bound of 11.72% using that point estimate. At exactly 1% per scan it would be 11.36%. The sensitivity code uses only 1,560 values and sets the threshold to their second largest, 37.37355. With **≥**, two pass, giving 2/1,560 and about 1.53% under independence. Strictly above that value or rounded to 37.4 gives one pass. The program’s actual number does not deliver its advertised empirical 1% family-wise bound. No label changes because the minimum candidate maximum triggering T4 is 47.4, above the largest control 40.84. Individual triggering pool measurements can be lower, including my MLc3 value 33.80.

For T5 the published two-sided exact p is 0.075519 for 18/26. Counting the two resolved one-step drifts gives 19/28, p=0.087159. **Every predicted Earth drift in the 28 is negative.** The test here reduces to a sign imbalance. Shared sessions and interference families invalidate a simple independent fair-coin interpretation. Neither result establishes a Doppler association. Report the signs descriptively, with a justified clustered null if inference is retained.

## (i) Manuscript reconciliation

The following ledger distinguishes arithmetic agreement with released products from defects in meaning. The measurement and sensitivity tables above give the numerical cross-checks.

* **§§1, 3, 4.1** — 59 rows, 37 scored, 22 unscored, 19 flagged NO_PUBLIC_DATA and three NOT_RUN, eight literature-only LIKELY and 14 UNEXPLAINED agree. The complete family table adds correctly. As coded, 17 yes + ten partial + BLC1 gives 28, including 27 SECURE or LIKELY. Nine have no primary detection, one of which is SECURE. These counts need the rounding correction in (c). The four recovery claims and the “no remaining” conclusion fail as described above.
* **§2** — wrong freeze hash and excessive timing certainty. A4’s thresholds and the old-placement failure are numerically reproducible. A2’s ≥20 per cell, the wide recovery requirement and the all-candidate pre-outcome implication are unsupported.
* **§3** — 992 reads from 851 URLs describes exactly the first 992 log entries through 06:19:32. The final log has **999 rows, 858 URLs, 978 distinct URL/channel intervals**, six subsequent HIP103388 reads and one T21-01 read. Fifteen archive MD5 fields are blank, including ten BLC1 entries. The log records windows, not individual HTTP ranges or transferred bytes. The 45–50 GB, byte identity and ~30 min indexing estimates cannot be established from this release. The 198 Phase 2 scan reads agree. The 10 GB cap cannot be audited. The supplied sample times and widths omit revision 1A, and the selected P20-10 cadence has 15 spectra in its first scan. BLC1 uses different sampling. Nineteen band rows, the nominal search settings and threshold values agree. `verdict.py` implements unreproduced published identification only for BLC1, despite broader wording. Specify eligible identifications and handle literature-only T5 and missing ratios explicitly.
* **§§4.2–4.4** — the Margot five, MLc6’s rounded 5.4 and the three single-threshold changes agree. MLc4/5 and MLc6 are partial. The secondary MLc8 track and absent C test materially qualify §4.2. “Every one we scored” for Price and Enriquez is false even allowing the post-hoc check, because P20-09 remains UNEXPLAINED. The original 24/2/2 and 18/8 arithmetic reproduces. The six joint changes comprise five promotions and one demotion. The claimed T4 family-wise level and “every RECURS value” need the qualifications in (h).
* **§4.5** — percentages agree at the tabulated grid, including 41.2% and 7.79%. BLC1 has 8/30, 23/30 and 23/30 at 10, 25 and 50. The GBT percentile range requires correction or explicit weighting. The 1,536 figure is for each arm and pools GBT with Parkes 10 cm. It excludes BLC1 and C. “Below 50” overgeneralizes beyond measured grid points.
* **§§1, 5–6** — BLC1 5/7 and ≥12.6 agree. P20-02 ON S/N 23, 18, 16, −0.039 to −0.059, narrow OFF ≤3.4, 12 comparison scans, elapsed 35.30 days, later S/N 64, 23, 41, 5.5, 38, 27 and one turbo detection agree. The lower endpoint rounds to **1439.06761**, not .06762. The 40 Hz, blanking and physical interpretation require (f). Phase 2 33, 15, zero and zero agree. Realized S/N **21.553–39.119** fits the loose 21–40 bracket but rounds to 22–39. The 2016–2019 interval is the sampling frame. The 2.9 MHz shorthand is approximate.
* **§§7–9** — the offline replay works. Raw regeneration instructions fail as supplied, discussed below. The known-track ≥90% statement is supported at 3.8 in-sample only. The bibliographic dates and absence claims need (j). Aggregate scorecard rows omit scan-level data, so remove “every measurement” and link the JSONs.

## (j) Language and prior work

The manuscript appropriately disavows extraterrestrial inference and refrains from interpreting the Phase 2 null. Keep that discipline. Separate data availability, primary hit, secondary track, formal indicator and physical attribution. A broad allocation or a receiver notch is weak context. Do not count an unobserved source as independently confirmed interference. No-evidence labels should never double as positive evidence. The 27/28 headline and post-hoc closure require correction even if all underlying signals eventually prove anthropogenic.

I searched for 2025–2026 reanalyses by MLc identifier, HIP target, BLC1, Price, archive and injection terminology, and checked the following material.

* [Painter et al., published 2025](https://doi.org/10.3847/1538-3881/adbc5e), [§V.5](https://arxiv.org/html/2412.05786v1), explicitly compares the eight GBT Price examples, recovering three at Level 2 and discussing the five misses. It also examines Ma, missing MLc1/4/5. The account of Ma is broadly fair. The claim of no event-by-event Price recheck misses this section. [Painter’s candidate discussion](https://arxiv.org/html/2412.05786v1) also uses other directions to infer interference.
* [Pardo et al. 2025, Table 2](https://arxiv.org/html/2505.03927v1) explicitly revisits **all eight** Ma signals. Two failed cross-correlation, three were in noisy bands, and three missed the visual selection. “No SOI re-check” is false. This is a recovery comparison without an independent physical disposition of all eight.
* [Ma](https://arxiv.org/pdf/2301.12670) itself reports the 2022 reobservations. The “press statements” attribution is misleading. [Choza](https://arxiv.org/pdf/2312.03943) is a much closer precedent on coarse-channel noise than the prior-art note suggests.
* The [Phuderoso README](https://raw.githubusercontent.com/Phuderoso/seti-case-files/main/README.md) supports the adjacent-cadence MLc6 statement but explicitly qualifies the association and drift tolerance. [Cold Case SETI](https://github.com/luizpersechini/cold-case-seti) is relevant public work. Preserve snapshots or commit links and distinguish repository claims from reviewed results. I did not independently validate all repository benchmarks or locate a clearly equivalent peer-reviewed 2026 cross-family battery. That search result confers no priority guarantee.

A defensible contribution is a common, inspectable comparison across selected families with local controls and sensitivity tests. Avoid claiming first use of these component checks or uniform application of one pipeline across every object.

## (k) Release and reproducibility

I found no obvious credential, private home path or unrelated personal record in the submitted text, data or source. REPORT identifies the director by name, the history has local/noreply author metadata, and the header claims a review in a missing `referee/` directory. Anonymize the submission if required and do not imply completed independent endorsement. No license file accompanies the code, prose or derived tables. Supply explicit reuse terms and source attribution, including the applicable release terms for each dataset. For example, the [2017 BL download page](https://seti.berkeley.edu/lband2017/downloads.html) states CC BY 4.0. Do not assume identical terms for every external product.

The raw reproduction path needs an actual clean-start test.

1. `catalog.py` runs its main loop before defining `add_parkes` and never calls it. The documented command overwrites the Parkes matches. `run_batch2.sh` skips bundled results, so the subsequent local control step lacks windows and .dat files on a fresh machine. The runner also assumes zsh, jq, a local venv and BSD time flags.
2. Separate immutable inputs, cached measurements and regenerated outputs. Fail on missing or mismatched windows. Check actual frequency bounds and hash inputs, parameters and code before reusing .dat files. Preserve the original Phase 2 sample. The live sampler may replace it.
3. A whole-file MD5 in metadata does not verify partial content. Record offsets, sizes, returned ranges and slice hashes. Reject non-206 responses before loading bodies. Thirty-one candidate JSONs contain nonstandard NaN literals. Emit null. The empty Phase 2 events CSV lacks headers. Include portable schemas, seeds, versioned citations, tested commands and a complete results manifest.

## Required changes

“FATAL” marks a claim or release defect that would mislead in the present version. The underlying data remain useful.

1. **FATAL** — Repair drift-grid comparisons and regenerate the population counts, scorecard, sensitivity tables and closure claims. State the difference between partial hits, filter-3 events and associated tracks.
2. **FATAL** — Separate missing C trials from measured failures. Retract unsupported recovery claims and show secondary detections, especially MLc8. Redo or explicitly leave unavailable the candidate-strength tests.
3. **FATAL** — Correct cache selection and hit vetoes, recalibrate with matched controls, evaluate the promised wide and T4 recovery, and address family-wise selection and association. Correct the T4 time origin. Until validated, present SECURE as a rule output with the supporting evidence for each case.
4. **FATAL** — Correct physical channel geometry and rerun affected detector and calibration stages, or limit claims explicitly to the tested storage slices. Report matched and missed injections by backend, drift and preprocessing. Preserve the failed Phase 2 gate.
5. **FATAL** — Correct the two-sightline argument, Price attribution and 40 Hz claim. Keep the useful later-cadence evidence outside the scorecard and replace categorical physical closure with a supported RFI assessment.
6. **NON-FATAL** — Correct history, disclose deviations and limits on proof of blinding, narrow BLC1 reproduction language, and fix catalog scope, prior art, numerical details and labels.
7. **NON-FATAL** — Repair raw reproduction, supply complete provenance and licensing, use valid machine-readable files and remove unsupported review claims.

VERDICT: REVISE
