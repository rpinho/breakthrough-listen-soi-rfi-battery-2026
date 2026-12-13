# Independent scientific referee report, round 3

## 1. Executive assessment

**Revise the availability claim before release.** The amended scorecard is reproducible for the 37 entries actually scored. I recover **23 RFI SECURE, 8 RFI LIKELY and 6 UNEXPLAINED**, including **22/4/2** among 28 entries with a nearby ON hit. The defensible scientific contribution is the comparison of explicit rules on selected archive data, with a useful demonstration of poor recovery in this configuration. Neither the number of physical identifications nor the prevalence of signals in the archive can be inferred from these counts.

**I found a usable public cadence for P24-06, flagged NO_PUBLIC_DATA.** The input catalog assigns the wrong receiver for the listed date. I retrieved spectral data from all six scans and found a nearby drifting feature in all three ON scans. This changes the accounting of missing observations. It does not invalidate the arithmetic on the 37 or justify adding an unmeasured verdict. The authors can retain that analysis by disclosing the omission and correcting the public denominator language.

I reviewed the protocol, amendments, history export, prior reviews and responses, public text, source, runner and metadata, inspected the waterfall, and parsed the data and result CSVs and JSONs, including the API cache, all 37 candidate files and Phase 2. In an isolated copy I ran `src/verdict.py --calibrate`, `--verdict`, `--sensitivity` and `src/t6_geometry.py`. Recursive comparison of the results directories found **no byte differences**. The Markdown table also regenerated exactly. I separately replayed the catalog and checked the underlying numerical records. Audit code and logs are under `_referee_audit/`, notably `check.py`, `check.log`, `spot.py`, `local.py`, `coverage.py`, `57858.json` and `p24.py` with six scan logs. My independent archive reads used checked HTTP 206 ranges, about 374 MB in total. I did not repeat the full injection campaign, verify whole-file hashes, authenticate git objects or observe the original blinding.

## 2. Status of the round-1 FATAL items

### 1. Drift precision and detection semantics — fixed for this result

`src/verdict.py` rounds the absolute drift divided by the step before testing index zero. T21-03 is −0.999949 steps and P24-02 +0.999996. The former is CONSISTENT and SECURE, the latter OTHER and UNEXPLAINED. The consistency inequality still uses decimal drift. Substituting integer index times step changes no classification. The disclosed P20-10 first-scan issue gives 4.68746 steps with 15 integrations versus about five with 16, both OTHER. The additive barycentric velocity correction should enter the frequency derivative with the positive sign used in `earth_drift.py`.

I get 25 OTHER, three CONSISTENT (MLc7, P20-08, T21-03), zero ZERO_DRIFT. All 28 predicted drifts are negative. The 19 sign matches give a two-sided fair-coin p of 0.087159, descriptive given shared sessions. The 28 comprise 17 three-ON hits, ten partial and BLC1 at 5/7. Only 12 ordinary entries have any matching filter-3 rows. P20-07 illustrates the association problem well at +0.115 versus tabulated +2.506 Hz/s.

### 2. Missing run C — fixed

MLc1 has 0/20 and is the sole UNTESTABLE case. MLc2 and E17-10 have 20/20. The six remaining primary negatives all have NOT_REDETECTED plus RECOVERY_UNAVAILABLE. MLc8 lacks a usable conversion ratio. P20-09 and P24-01/03/04/05 lack tabulated S/N. Four of the six are UNEXPLAINED as stated. In the selected cadences the secondary ON maxima are 21.51/39.25/41.87 for MLc8, 18.48/12.89/25.92 for P24-03 and 32.18/54.27/27.04 for P24-05. MLc8's +0.128/+0.138/+0.138 Hz/s and frequencies near 1724.970650–1724.970869 MHz agree well with [Margot et al., Table 3](https://arxiv.org/pdf/2308.02712#page=10) allowing for epoch. Use “approximately consistent” for this comparison.

### 3. Controls and T4 — bugs fixed, adequately limited to descriptive evidence

* `cache.window_for` tests the actual endpoints, and `dat_for` requires the corresponding candidate-specific file. `signal_free.py` uses both and vetoes nearby hits. All 260 ordinary positions fall inside logged windows containing the corresponding candidate in all six scans, 1,560 checks. The unbundled hit files prevent independent verification of each veto. BLC1 adds six OFF maxima with a different generator, separate per-scan drifts and no equivalent hit veto.
* At 6.0 I count 0/266 narrow alarms and 788/1,038 known-track recoveries. At 3.8 I count 2/266 and 1,032/1,038. This is the first qualifying grid point. The illustrative exact 95% interval of 0.1–2.7% presumes fixed thresholds and independent samples. Wide gives 2/260 at 33. T4 gives 16/1,638 at 26.4. REPORT §3's 266 applies only to narrow. The missing wide and T4 recovery experiments are disclosed. Controls avoid conspicuous hits, reuse scans and lack the full candidate selection process. These rates cannot calibrate physical false associations.
* `t4_fix.py` propagates a best hit from ON start to comparison midpoint and retains midpoint separation for bandwidth. Without a hit the center remains at the literature frequency. Across 528 original comparison records, 54 were excluded. Using signed separations and half the first scan length reproduces retained detected centers to within 0.44 Hz, worst for P20-10. I verified the drift predicates and selected maxima. BLC1 already uses scan start. The scorecard consumes the corrected file. Raw candidate JSONs still contain obsolete T4 values.
* The control maximum 84.464570 gives one inclusive exceedance in 1,638, zero if rounded up to 84.5. No verdict moves. The empirical union bound for 12 is 0.73% at full precision. At a nominal independent 1% per scan, 12 give 11.36%. Neither is a validated candidate probability. At narrow 6.0 MLc6 moves to UNEXPLAINED and P20-01/03 to LIKELY. Requiring drift agreement of the strongest peak demotes E17-03/05/06/07 and P20-08 to LIKELY, P20-05/06 to UNEXPLAINED. The joint 6.0/10 variant changes six, five toward SECURE. All agree.

### 4. Geometry and completeness — adequately limited

The 44 ordinary cadence entries yield 1,536 trials per arm. Direct counts agree with REPORT §4.5.

| Nominal local S/N | 8 | 10 | 15 | 25 | 50 |
|---|---|---|---|---|---|
| ON-only events | 0/288 | 0/298 | 0/342 | 0/307 | 124/301 |
| All-six false passes | 0/326 | 0/288 | 0/314 | 0/300 | 24/308 |

There are zero matched scan hits among the 1,235 lower-grid A trials. At 50 the split is 38/125 on older slices and 86/176 on newer GBT plus Parkes. Eighteen candidates per geometry, 13–44 and 15–52 trials per signed cell, zero events at zero drift and 22/24 false passes at absolute drift 4 agree. The 485 matched A ON hits give 10th/50th/90th percentiles 0.20384/0.21448/0.26724. **Every one is at nominal 50**. This conditional ratio cannot establish a universal scale at low S/N. The cited flattening change from 2/12 to 10/12 is documented in round 1 §e, a single-cadence experiment I did not repeat.

There are 16 ordinary run-C entries with 20 trials, E17-02 with 17, and BLC1 with 140 single-scan trials. E17-06's 0/20 is an event endpoint. BLC1 has ratio 0.9202 and ON recovery 8/30, 23/30, 23/30. The older 1,033,216-channel geometry remains uncorrected. The limits on inference are appropriate.

Phase 2 has 33 windows, 198 scan reads including 90 older ones, 3,504 hits, zero filter-3 rows, 0/15 planted recoveries at S/N 21.553–39.119, and 0/9 recovered among trials eligible for the 80% gate. The two-sided exact 95% upper endpoint for 0/9 is 33.6% under independent binomial sampling. **Method not validated** is correct. The search function does not open the seal. The deterministic plaintext seal and search and unseal products first appear together in history.

### 5. P20-02 frame test — fixed and independently corroborated

For the first HIP 54677 ON scan, guppi_57517_08789, I read one frequency block across 16 rows using independent HDF5 range code. A fit to row maxima gives −0.04150 Hz/s. Indexed de-drifting with the stated grid, median baseline and MAD gives **1439.067713924 MHz, −0.0390784 Hz/s, S/N 99.8709**, matching the post-hoc JSON. The exact margin matters. Using nominal 4 instead of the maximum sampled absolute drift changes the margin by one channel and gives 103.65 at the same peak. The turbo values are a separate statistic.

The original turbo ON S/N round to 23/18/16, slopes −0.039 to −0.059, narrow OFF maximum 3.3913 and corrected T4 maximum 5.0898 over 12. Independent Astropy calculations give 138.898°, 35.297824 days and fixed-direction shifts −25,721 and −32,686 Hz. The six later track offsets are −39.70, −48.20, −59.55, −73.72, −85.07 and −99.24 Hz. The range 1439.06761–1439.06767 MHz, S/N 64/23/41/5.5/38/27 and sole first-scan turbo hit agree. The reversed waterfall shows later OFF power and a broadband rise late in HIP102362. That weak searched maximum alone has little evidential weight. The row description is supported by round 2's archive check. [Price Appendix A](https://arxiv.org/pdf/1906.07750#page=17) assigns the roughly 1 kHz example to panel a and the 40 Hz discussion to b. The revised attribution, strong preference for interference and separation from the scorecard are justified.

## 3. New issues and round-2 disposition

### Public data overlooked for P24-06

`data/candidates_literature.csv` assigns HIP116215, MJD 57858, 1814.54601 MHz to L. The bundled HIP116215 API response already contains three GBT scans that day centered at 2300.390625 MHz. `src/catalog.py:75–94` discards them by receiver before date matching. `src/verdict.py:132` converts NO_MATCHING_SCAN to NO_PUBLIC_DATA. At this overlap frequency a receiver label is insufficient.

I queried [the archive for MJD 57858.56–57858.60](http://seti.berkeley.edu/opendata/api/query-files?target=%25&telescopes=gbt&file-types=hdf5&grades=fine&limit=500&time-start=57858.56&time-end=57858.60). Session AGBT17A_999_44, scans 0038–0043, alternates HIP116215 with HIP115126, HIP115401 and HIP115404. All six headers give 16 integrations and coverage **1797.94922–2802.83203 MHz**. I read the block containing channel 353721345 in each. My exploratory ±2 kHz, ±4 Hz/s search gives the following midpoint peaks.

| ON scan | MHz | Hz/s | Local track S/N |
|---|---:|---:|---:|
| 0038 | 1814.546591 | −0.193 | 33.23 |
| 0040 | 1814.546466 | −0.135 | 38.89 |
| 0042 | 1814.546371 | −0.154 | 14.07 |

The intervening and final OFF search maxima are 6.00, 4.84 and 5.35. These are exploratory free-drift maxima. Applying the narrow 3.8 cutoff to them would be invalid. [Painter §IV.1](https://arxiv.org/html/2412.05786v1) reports −0.212 Hz/s. My check establishes usable public coverage and nearby power, without establishing signal identity, T1a or a verdict. The protocol's query caveat is helpful, but the release now has a concrete counterexample to “37 that have usable public data” and “19 no usable public data.” At least 38 have accessible coverage including this one. The measured set remains 37.

### Round-2 FATAL 1 — Parkes fixed for the released measurements

All nine original pools have six exact overlaps apiece. A6 drops all 54, and I found no retained own-scan or suffix-normalized own-target match. The selected P20-09/10/12 pools each have six comparisons, maxima 5.565/90.652/179.208 and 0/1/0 drift-consistent exceedances. P20-12 retains OFF at 33.41. The sensitivity evidence is corrected. The six-scan restriction is explicit and acceptable.

**The archive recipe runs a different experiment.** Replaying `catalog.py` changed precisely these three candidate records. Each of nine pools now has 12 external scans. A6 discloses this, yet REPORT §7 directs readers to overwrite the original inputs. The batch selector also requests T21-01/02, both OK in metadata. Adding successful measurements changes the sorted candidate indices that seed `signal_free.py`. A reproducible original run needs the bundled catalog, the original 36 ordinary IDs plus BLC1, an empty work cache and the A6 exclusion step.

### Round-2 FATAL 2 — central interpretation fixed, residual scope errors

The revised narrative distinguishes nearby hits, rule outputs, four band-only positives among the 28, BLC1 companion peaks, the failed gate and the separate post-hoc test. BLC1 has +0.034 versus −0.056575 Hz/s. At 13:02:35 the three peaks are 712.001755/856.002110/1062.002617 MHz at 109.14/16.56/12.64. All three also pass at 13:47:46. “In one scan” is a valid example. The A3 screen supports corroboration only. REPORT §6 omits this third route to SECURE.

The family table checks out in SECURE/LIKELY/UNEXPLAINED order. Ma 3/4/1, BLC1 1/0/0, Enriquez 9/1/0, Price 8/1/2, Traas 2/0/0 and Painter 0/2/3. All eight scored LIKELY are band-only. The 22 unscored split 8/14 by band, with 19/3 availability flags as *encoded*. Use 59 entries across nine families, six contributing measurements. “9 papers” in LAUNCH_FACTS conflates families and sources. Its last pipeline one-liner omits run A despite BLC1 recoveries at 10 and 25. The grid CSV gives fractions only. Cite the injection rows for denominators. REPORT §9's proposed pooled ratio cannot supply five missing published strengths.

The log contains 999 entries, 858 URLs, 978 distinct URL/channel intervals, 15 blank MD5s and 36 two-block reads. T21-01 has one completed logged window in an unfinished run, T21-02 three. T21-01 is L-band gpuspec by filename, T21-02 S-band rawspec. The quoted 45–50 GB is an estimate. Range totals, byte identity and the Phase 2 byte cap cannot be certified. T4's 3 kHz is a **half-width around the predicted frequency**. P20-05's two exceedances lie 4.26 and 6.04 kHz from the unpropagated reference. Target labels also need not imply spatial independence. GJ412A is only about 0.0074° from P24-01's GJ412B and supplies its 11.71 maximum, relevant to the joint sensitivity variant.

### Chronology, prior work and hygiene

The history supports an initial design at f9b6fbe 00:44:36 UTC, A1 00:46:06, literature list 00:54:56 and A2 01:00:00, 136 s before first logged candidate completion. A3 at 01:30:45 follows 13 GBT candidate/pool reads and precedes the first Parkes probe completion at 01:31:46. A4 and calibration at 06:25:17 precede the first committed verdicts at 06:35:27. The post-hoc reads at 06:28–06:31 precede that same commit. A5 at 07:05 and A6 at 07:15:55 plus 07:16:12 are plainly retrospective. The file-stat export cannot prove execution order, recover the original scorecard or establish lack of inspection. I see no evidence of direct threshold optimization on candidate OFF/T4 amplitudes. Calibration uses BLC1 array lengths, and the redraw uses T1a references and hits. The revised REPORT generally conveys the timing fairly. `CITATION.cff` still advertises a pre-registered battery without qualification.

[Painter §V.5](https://arxiv.org/html/2412.05786v1) does compare the eight GBT Price examples, three at Level 2. [Pardo Table 2](https://arxiv.org/html/2505.03927v1) is correctly described as a recovery comparison. PRIOR_ART's concluding claim of reproducing both Ma baselines verdict by verdict exceeds the comparison supplied, especially for MLc8. Cite versions for figure numbers. The linked Price preprint uses 7–9 and Painter v1 uses 10 for the six candidates. I did not verify every repository benchmark or establish priority.

I found no obvious credentials, private home paths or unrelated personal records. The director's name and ORCID, local/noreply history addresses and internal launch instructions are visible. Remove identifying metadata for anonymous submission. LICENSE and the stated CC BY 4.0 scope for original material are present. Link upstream data and metadata terms separately. The claimed README DOI badge is absent. Bundled JSON parses strictly. Reruns still permit NaN in scorer output, and Phase 2 writes a headerless empty event frame. Cached hit reuse depends on names alone. Missing corrected T4 files now raise, although an empty object still selects obsolete T4. The dormant Phase 2 event branch retains the old drift comparison, loose time matching and no suppression of UNEXPLAINED on gate failure. None changes this empty search.

## 4. Required fixes

1. **FATAL — Correct the P24-06 availability statement and release accounting.** Mark the accessible but omitted cadence explicitly in the catalog, scorecard, flags and all summaries. Preserve the 37 as the scored subset. Moving this one case gives 18 remaining query failures and four unrun or omitted entries. Alternatively run the full amended procedure as a separately disclosed extension and regenerate dependent products. Check coverage from headers near receiver boundaries. Do not fold my exploratory peaks into the verdict.
2. **NON-FATAL — Separate exact replay from expanded analysis.** Correct §7 as detailed above, preserve the measured pools and ID manifest, document BSD time and fresh-cache assumptions, and validate corrected T4 completeness. Stabilize serialization, validate ranges before loading bodies and preserve slice hashes in future runs. Repair dormant Phase 2 branches before reuse.
3. **NON-FATAL — Align public metadata and numerical qualifications.** Correct the launch one-liner, paper count, references, citation title, T21 descriptions and missing-strength proposal. Give distinct calibration denominators, specify T4 half-width, retain the BLC1 exception and identify the selected S/N population. The promised observed/Earth drift ratio is still missing. The response points to an S/N ratio, a different quantity. Supply reference-scan steps and the drift ratios.
4. **NON-FATAL — Narrow prior-work wording and clean release metadata.** Replace the unsupported verdict-by-verdict reproduction claim, pin external comparisons, remove internal launch instructions and the dangling DOI reference, and distinguish upstream reuse terms. Independent matched controls and wide/T4 recovery would be necessary for stronger physical association claims.

VERDICT: REVISE
