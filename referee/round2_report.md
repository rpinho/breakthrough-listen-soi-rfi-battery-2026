# Independent scientific referee report, round 2

## 1. Executive assessment

**Revision required.** I reproduce **23 SECURE, 8 LIKELY, 6 UNEXPLAINED** among 37 scored entries and **22/4/2** among the 28 with at least one nearby ON hit. The revised counts survive the tests below. The strongest contribution is a reproducible comparison of rule outputs across selected literature entries, including a useful negative result on detector performance. The data do not establish physical identification of 26 published signals.

**A newly identified Parkes selection error compromises the evidence released as other-target recurrence.** Every one of nine Parkes 10 cm pools contains the entire cadence under test. All three purported drift-consistent exceedances for P20-12 come from that cadence. Removing the overlapping scans leaves the headline labels intact on available data. The published evidence and the claim of an independent comparison still require correction before release.

I read the manuscript, front matter, protocol, amendments, previous review and response, source and history, inspected the waterfall, and parsed the JSON and CSV products including the candidate files, API cache, cadence metadata, log and Phase 2. In an isolated copy I ran `src/verdict.py --calibrate`, `--verdict`, `--sensitivity` and `src/t6_geometry.py`. Recursive comparison found **no byte differences** in results. The Markdown table also regenerated exactly. With network queries disabled, the cached catalog replay reproduced all cadence records, including the faulty pools. I independently checked the numerical products and three archive scans. I did not repeat the full archive analysis, verify whole-file checksums, authenticate git objects or observe who saw the data. Audit materials include `_referee_audit/checks.py`, `checks.log`, `pool.py`, `spot.py`, `weak.py` and their archive logs.

## 2. Status of the five round-1 FATAL items

### 1. Drift precision and detection semantics — fixed for the headline

In `src/verdict.py:194–206`, rounding the absolute observed drift divided by the step gives zero only at index zero. T21-03 is −0.999949 steps, now CONSISTENT and still SECURE. P24-02 is +0.999996 steps, now OTHER and UNEXPLAINED. The three-step consistency test still uses the decimal drift. Substitution of the reconstructed grid value leaves the classifications unchanged. The step should come from the reference scan, as discussed below.

I get 25 OTHER, 3 CONSISTENT (MLc7, P20-08, T21-03), zero ZERO_DRIFT. All 28 Earth terms are negative. The descriptive sign count is 19/28 and the two-sided fair-coin probability is 0.087159. Shared sessions undermine independent-trial inference. The sign of the additive barycentric correction in `earth_drift.py` is appropriate. The frozen formula has the opposite sign, now acknowledged.

There are 17 three-ON hits, ten partial and BLC1 with 5/7. Only 12 non-BLC1 entries have positive filter-3 match counts. REPORT distinguishes these endpoints. The short public summaries still need that distinction.

### 2. Missing candidate-strength recovery — fixed, with method qualifications

I traced the nine T1a negatives through the candidate JSONs and `verdict.py:187–189,229–236`. MLc1 has 0/20 and is the only UNTESTABLE case. MLc2 and E17-10 have 20/20 each. MLc8 has no usable ratio. P20-09 and P24-01/03/04/05 lack published S/N. All six missing trials carry RECOVERY_UNAVAILABLE alongside NOT_REDETECTED. The unexplained four are MLc8, P20-09, P24-03 and P24-05. REPORT §3 defines NOT_REDETECTED too narrowly for this combined flag.

MLc8's secondary ON peaks are 21.51, 39.25 and 41.87 at 1724.970650, .970761 and .970869 MHz with +0.128, +0.138 and +0.138 Hz/s. This is good agreement with the alternate first-scan parameters in the catalog, allowing for epoch and resolution. P24-03 gives 18.5, 12.9, 25.9 near +0.119. P24-05 gives 32.2, 54.3, 27.0 with changing slopes. Power near all three is supported. Identity remains a separate question.

### 3. Controls, timing and recurrence — original bugs fixed, new material defect

* `cache.window_for` checks both band edges. `dat_for` requires the matching candidate-specific hit file. `signal_free.py` reads it for each scan. I matched all 260 positions to logged windows containing the published frequency in all six scans, **1,560/1,560** checks. The .dat contents are absent, so I cannot independently certify every hit veto.
* The narrow sample adds six BLC1 OFF maxima. At 6.0 there are 0/266 alarms and 788/1,038 known-track recoveries. At 3.8 there are 2/266 and 1,032/1,038. This is the first qualifying grid value. The illustrative exact 95% interval of 0.1–2.7% for alarms is reasonable under fixed-threshold independent sampling. Wide gives 2/260 at 33. T4 gives 16/1,638 at 26.4. A5 discloses the missing wide recovery requirement and REPORT discloses missing T4 recovery. These are empirical calibration results. Controls avoid strong hits, share scans and do not measure accidental associations in candidate-like environments. BLC1 controls use separate per-scan drifts without the same hit veto.
* `t4_fix.py:37–50` correctly propagates the best ON start frequency to each comparison midpoint, retaining midpoint separation for bandwidth. With no hit it leaves the literature frequency fixed. I checked the 528 records, drift predicates and centers against signed time separations. Using half the first scan length reproduces the detected centers to within 0.44 Hz even for the unequal-length Parkes case. BLC1 already used start time. `verdict.py:171` consumes the corrected product when present.
* The high-threshold check now includes BLC1 once. The maximum control is 84.464570246, yielding one inclusive exceedance, zero if rounded up to 84.5. The union bound using the empirical rate is 12/1,638 = 0.733%, with substantial sampling uncertainty. At 1% per scan, independence would give 11.36% across twelve. REPORT §4.4's **1,716 is wrong**. There are 260 × 6 + 6 × 13 = **1,638**. The sensitivity result of no label changes holds.

These limitations are tolerable for a descriptive scorecard. The Parkes contamination detailed in §3 below precludes closing the recurrence issue as a whole.

### 4. Physical geometry and completeness — adequately limited

Both arms contain 1,536 trials over 44 cadence entries. I recover the following filter-3 counts from the JSONs.

| Local S/N | 8 | 10 | 15 | 25 | 50 |
|---|---|---|---|---|---|
| ON-only | 0/288 | 0/298 | 0/342 | 0/307 | 124/301 |
| All-six | 0/326 | 0/288 | 0/314 | 0/300 | 24/308 |

There are no matched ON-only scan hits in the 1,235 lower-grid trials. At 50 the split is 38/125 on older slices and 86/176 on newer GBT plus Parkes 10 cm. Eighteen candidates per geometry, no events at zero drift, 22/24 false passes at absolute drift 4 and signed-cell ranges 13–44 and 15–52 agree. The 2/12 to 10/12 flattening result is from the first referee's experiment. I did not repeat it. A5 and REPORT adequately limit the claims to the preprocessing, idealized profiles and storage boundaries tested. A backend-by-drift table would improve the release.

Phase 2 has 33 records, 198 scan windows including 90 older ones, 3,504 scan hits, zero filter-3 rows, 0/15 recoveries at S/N 21.553–39.119 and 0/9 recoveries among trials eligible for the 80% gate. The two-sided exact 95% upper endpoint is 33.6% assuming independent binomial trials. I replayed seed 20261214 against logged bounds and recovered the seal. The search path does not open it. **Method not validated** is correct. No prevalence inference follows.

### 5. P20-02 frame test — fixed, with a new archive check

Using the archive directions in the revised JSON and independent Astropy calls at both epochs, I obtain separation 138.898°, elapsed time 35.297824 d and shifts **−25,721 and −32,686 Hz** for the two fixed sightlines. The observed offsets relative to the first HIP 54677 track peak are −39.70, −48.20, −59.55, −73.72, −85.07 and −99.24 Hz. The later range 1439.06761–1439.06767 MHz, S/N 64, 23, 41, 5.5, 38, 27 and sole first-scan turbo hit agree. Original ON values 23, 18, 16, drifts −0.039 to −0.059 and narrow OFF maximum 3.391 agree.

My independent reader used validated HTTP 206 ranges and h5py, about 160 MB of response bodies in total. I took each spectrum's brightest bin within 100 channels either side of 1439.067700 MHz, without bundle detection code. Median frequencies on the first HIP 54677 and HIP 103388 scans were **1439.067713924 and 1439.067674227 MHz**, matching both released peaks to the displayed precision. Linear fits gave −0.0415 and −0.0292 Hz/s. The second slope is closer to the turbo hit than to the −0.0194 track-grid maximum.

The reversed-axis waterfall shows conspicuous later OFF power and a large broadband excursion in HIP102362. Contrary to the description of corruption in most rows, the first 12 row maxima in my extract trace a continuous line from 1439.067649 to .067640 MHz at about −0.041 Hz/s. Median power rises from roughly 3–4 × 10¹⁰ to 1.8–5.9 × 10¹¹ in the last four rows. Report that observation and avoid diagnosing the cause from display contrast. This independent check supports the weak fourth scan despite its uncalibrated searched maximum.

[Price Appendix A](https://arxiv.org/pdf/1906.07750#page=17) assigns the roughly 1 kHz example to panel a and the 40 Hz discussion to b. REPORT now gets this right. The opening docstring of `src/posthoc_p20_02.py` still assigns the former to P20-02. The post-hoc result strongly favors interference and appropriately leaves the scorecard unchanged.

## 3. New issues and numerical reconciliation

### Parkes T4 includes the observations it is testing

In `src/catalog.py:159–162`, comparing a suffixed archive target such as HIP15330_S with the bare HIP15330 never excludes that source. Unlike the GBT branch at line 113, this branch also omits the cadence URL exclusion. I intersected the six scan URLs with each pool in `data/cadences.json`. All three cadences each for P20-09, P20-10 and P20-12 have six exact overlaps apiece, **54 of 108** comparison entries. The remaining six per pool are available comparisons. The following is a removal-only diagnostic on the selected cadences, without replacement scans.

| Candidate | Largest overlapping S/N | Largest external S/N | External drift-consistent exceedances at 26.4 |
|---|---:|---:|---:|
| P20-09 | 5.06 | 5.57 | 0 |
| P20-10 | 59.21 | 90.65 | 1 |
| P20-12 | 115.36 | 179.21 | 0 |

For P20-12 all three counted drift matches are HIP15330_R or HIP15330_S, at 32.65, 34.46 and 76.48. The external exceedances are on HIP13389 and fail drift agreement. The drift-restricted variant must lose this RECURS basis. OFF alone still passes at 33.41. P20-10 also retains OFF and external recurrence. P20-09 remains below threshold in the six genuine comparisons. Filling the intended pools could change the results. The current target lists, sample counts and P20-12 sensitivity evidence mislead even though the main counts survive deletion.

### What the public numbers establish

* The family table, 59 entries across nine families, 37 scored, 19 unavailable under the query rules, three NOT_RUN, and the 8/14 literature-only split reconcile. The scored family counts in SECURE/LIKELY/UNEXPLAINED order are Ma 3/4/1, BLC1 1/0/0, Enriquez 9/1/0, Price 8/1/2, Traas 2/0/0 and Painter 0/2/3. The remaining 17 entries in the last three unscored families reconcile. Siemion predates BL and BLC1 draws on two papers. Use nine **families**, with six contributing measurements. The launch assertion that exactly 37 had usable public data conflates scoring with availability.
* All eight scored LIKELY rows rely on T3 alone. P20-07's reference is +0.115 Hz/s against a published magnitude 2.506. Its three secondary slopes are −2.555, +0.114 and −3.646. The highest-S/N hit need not represent the published track. P24-02's reference is 537 Hz above the nominal frequency. Say “28 entries had a nearby ON hit, of which 26 triggered an indicator” throughout README and LAUNCH_FACTS. Avoid implying independent recovery or confirmation of 26 emitters. The `evidence` field is blank for LIKELY entries, whose band evidence is in T3.
* The three changes at 6.0, seven under drift restriction, and six joint changes including five promotions agree with every listed ID and direction. MLc6 OFF values round to 4.6, 5.3 and 5.4. The corrected P20-02 T4 maximum in `t4_fixed.json` and the scorecard is **5.08981 → 5.1**. REPORT §5 uses the superseded 5.17810 → 5.2.
* BLC1's 5/7, +0.034 versus −0.056575, companion frequencies and S/N 109.14, 16.56, 12.64 at 13:02:35 agree. The A3 screen passes. The >10 GB plus time cut in code selects seven 14.36 GB scans in the cache. The scoring slice is 0.5 MHz from a 2 MHz read. Disclose both differences from A3. The 0.9202 ratio and recoveries 8/30, 23/30, 23/30 agree. Use “peaks near predictions” in README to avoid implying full intermodulation verification.
* REPORT §4.5's **420** matched run-A ON hits are GBT only, with percentiles 0.20382/0.21455/0.27202. Parkes 10 cm adds 65, giving 485 and 0.20384/0.21448/0.26724. The rounded ratio remains valid. LAUNCH_FACTS cites grid and geometry tables which lack the individual ratios. Cite the candidate JSON arrays. Restrict “every injected signal” to the run-A grid, since BLC1 recovered some at 10 and 25.
* Run C exists for 18 entries. E17-02 has **17** trials, 16 other ordinary entries have 20 each, BLC1 has 140 scan trials. `score.py:228–230` uses the best hit drift when available and the tabulated drift otherwise. The usual endpoint is a filter-3 match, stricter than any ON hit. E17-06 reports zero recovery despite matched hits on the second and third ONs in **20/20** trials. BLC1 uses single-scan hits. Report denominators and endpoints explicitly. A detected-only ratio applied to an ML S/N is approximate. A pooled ratio alone cannot supply the five missing published strengths in §9.
* I confirm 19 band rows, 999 log rows, 858 URLs, 15 blank MD5 fields and one T21-01 row. The transfer estimate of 45–50 GB and the Phase 2 byte budget cannot be verified from window logs. **36** HDF5 reads cover two adjacent blocks, including the main E17-01 and E17-07 scans and their comparison pools. The single-slice description is incomplete. Rev 1A blocks span about 2.973 MHz. In P20-10 the first scan has 15 integrations while the reference is scan 4. Its +0.047832 divided by the stored step is 4.68746, consistent with five steps for 16 integrations. Both yield OTHER. Use the actual best-scan grid.

### Chronology, prior work and reproducibility

The supplied 14-commit file-stat history supports a prospective design. UTC times on December 13 are f9b6fbe 00:44:36, A1 00:46:06, catalog of literature entries 00:54:56, A2 01:00:00, A3 01:30:45, A4 06:25:17, first verdict products 06:35:27 and A5 07:05:00. The 136 seconds in REPORT §2 end at the first E17-06 **window fetch**, not scoring completion. Six cadence and seven pool reads precede A3. The first logged BLC1 probe ends at 01:31:46. A4 records calibration after measurements, before the first committed verdicts. Calibration uses BLC1 array lengths for grouping and the redraw uses T1a references and hits. I see no optimization on candidate OFF or T4 amplitudes. Search, seal and unseal first appear together. This cannot prove execution order, blinding or lack of interim inspection. A5 explicitly acknowledges outcomes. The original scorecard itself cannot be recovered from this text export.

The public title and launch language overstate the scope of pre-registration. A local design preceded logged candidate reads. The final implementation includes later choices and departures beyond five bug fixes. Phase 2 samples the first eligible observation per selected target and restricts injections to the central 80% outside the nominal central exclusion, contrary to uniform full-window placement. The drift-restricted test is post-outcome and retains only the globally strongest peak per scan if consistent. It never searches for a weaker consistent peak. No evidence demonstrates deliberate tuning.

[Painter §§IV.1 and V.5](https://arxiv.org/html/2412.05786v1) supports the HIP pair attribution and prior Price comparison. [Pardo Table 2](https://arxiv.org/html/2505.03927v1) is a recovery comparison, so the claim of confirming Pardo's interference diagnoses should be removed. [Choza](https://arxiv.org/pdf/2312.03943) is appropriately credited for coarse-channel noise bias. PRIOR_ART's concluding claim of reproducing both Ma baselines verdict by verdict goes beyond the released comparison, especially for MLc8. Use version-specific figure numbers and separate published work from repository claims. I did not independently verify every external project or priority claim.

No obvious private home paths, credentials or unrelated personal records surfaced. The director's name and ORCID are identifying metadata, with local and noreply addresses in history. Remove these in an anonymized submission. CC BY 4.0 is supplied for original material. Keep upstream metadata and data terms separate and link applicable releases. LAUNCH_FACTS references an absent DOI badge and contains internal publication instructions.

Offline replay works. The archive instructions would also attempt the two NOT_RUN TESS entries with OK metadata. The runner uses BSD time options and persistent locks. Existing .dat files are reused by name alone. Missing corrected T4 silently selects old measurements. The current bundled JSON parses strictly and the empty events CSV has headers, but `score.py` still permits NaN and `phase2.py:177` creates a columnless empty frame. The Phase 2 code retains the old drift comparison and can emit UNEXPLAINED on gate failure if events exist. Neither branch affects this empty run.

## 4. Required fixes

1. **FATAL — Parkes recurrence evidence.** Normalize S/R target suffixes, reject every cadence URL, test pool disjointness and refill with the nearest eligible other targets where available. Regenerate affected T4 records, evidence, sensitivities and summaries. If replacement data cannot be obtained, publish the six-scan restricted analysis with that limitation and an explicit post-outcome amendment.
2. **FATAL — public interpretation.** Limit release claims to nearby hits and rule outputs on selected entries. Distinguish the prospective design from the amended implementation, explicitly name the run-A subset, and remove claims of physical confirmation based on a band or unassociated peak. Preserve both the failed Phase 2 gate and the separate post-hoc status of P20-02.
3. **NON-FATAL — numerical and provenance corrections.** Fix the T4 denominator, P20-02 maximum and row-quality description, timing endpoint, slice counts, ratio population, run C denominators and flags, BLC1 deviations, and Price docstring. Supply the promised drift ratios and reference-scan steps. Update the literature and launch wording described above.
4. **NON-FATAL — release reproducibility.** Fail closed on missing corrected measurements, serialize strict JSON and stable CSV schemas on rerun, document platform and sample selection, and separate cached from fresh runs. Preserve slice hashes, response ranges and parameter provenance in future pulls. Fix the dormant Phase 2 branches before reuse. Any calibrated physical false-association claim would require independent matched controls and the missing recovery experiments.

VERDICT: REVISE
