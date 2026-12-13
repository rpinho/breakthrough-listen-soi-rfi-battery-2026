# Round 3 confirmation

- **1. P24-06 availability — NOT AS STATED.** A7, README, LAUNCH_FACTS §2, REPORT §§4 and 6 and results/scorecard.csv agree on 18 query failures, 3 not run and 1 missed. P24-06 has PUBLIC_DATA_NOT_SCORED, a cadence and receiver note, NOT_RUN and literature-only UNEXPLAINED, with no exploratory peaks used. The response misidentifies a section.
- **2. Replay — CONFIRMED.** REPORT §7 separates offline replay from the archive rerun, preserves data/cadences.json and the 36 ordinary IDs plus BLC1, and specifies BSD time and a fresh cache. In an isolated copy, --verdict and --sensitivity reproduced the scorecard, four variant CSVs and sensitivity.csv byte for byte. The 37 OK rows match the measurement IDs and retain 23 SECURE, 8 LIKELY and 6 UNEXPLAINED. The response explicitly defers range checks, hashes, serialization and dormant Phase 2 repairs.
- **3. Metadata — NOT AS STATED.** The nine families (six scored), CITATION.cff title matching README, and all 28 defined observed/Earth ratios check out. REPORT §6 states the half-width and GJ412A/B separation, but misstates the maximum. The final launch line omits the explicit run label. Version pins and reference-scan steps are explicitly deferred.
- **4. Prior work and DOI — CONFIRMED.** PRIOR_ART.md lines 50–52 now describe a comparison and disclaim method reproduction. LAUNCH_FACTS remains a facts sheet. Its DOI and the README badge both match the release DOI in zenodo_receipt.json, 10.5281/zenodo.25146704.

## Discrepancies

- REPORT gives the split in §§4 and 6, while the response cites §§5 and 6. Section 5 covers P20-02. The preserved data/cadences.json still records P24-06 as NO_MATCHING_SCAN without the annotation requested in round 3. The correction is applied in src/verdict.py and disclosed in A7.
- LAUNCH_FACTS §5 says “our ON-only grid” at S/N 8 to 25. This identifies the intended grid by description, but only §§1 and 2 explicitly name run A.
- REPORT §6 repeats the round-three referee’s incorrect attribution. For P24-01, results/t4_fixed.json and the replayed scorecard give HIP53160 the overall maximum of 11.837. GJ412A peaks at 11.708. Also, ±3 kHz is the maximum half-width, as qualified in §3. The half-width varies under src/t4_fix.py line 56 and is ±1 kHz for these scans.
- PRIOR_ART.md line 51 points to REPORT §6 for the Ma comparison. It appears in §4, lines 130–134.

CONFIRM: DISCREPANCIES


Authors' note (v1.0.1): all four discrepancies corrected in the text (REPORT §6 T4 window and P24-01 maximum, PRIOR_ART section pointer, response section pointer, LAUNCH_FACTS run A label; A7 now notes cadences.json). No number in the results changed.
