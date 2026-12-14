# Breakthrough Listen signals of interest, re-checked with one RFI battery written down before the data

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25146703.svg)](https://doi.org/10.5281/zenodo.25146703)

The question: when the same frozen set of interference tests is applied to the published Breakthrough Listen signals of interest that
have public data, what is left?

We collected 59 narrowband signals from nine families of papers (Ma et al. 2023's eight ML signals, BLC1, and candidates from the Enriquez 2017,
Price 2020, Traas 2021, Franz 2022, Siemion 2013, Gajjar 2021 and Painter 2024 searches). We committed the tests and the verdict rule to
git before reading any of their archive data, and ran them on the 37 we could score from public archive data.

## What we found

**Of 37 scored: 23 RFI SECURE, 8 RFI LIKELY, 6 UNEXPLAINED.** These are outputs of the frozen rule, after bug fixes a blind referee
found (disclosed as post-outcome in `FREEZE_AMENDMENTS.md` A5 and A6).
- 28 had a turboSETI hit near the published frequency in at least one ON scan. 26 of those triggered an interference indicator of the
  battery (for 4 it is only the frequency band). The two that didn't, P20-02 and P24-02, were already called interference by their
  authors. These are rule outputs, not 26 independent identifications.
- For P20-02 we also looked, after the fact, at the cadence Price et al. 2020 point to: a line at nearly the same frequency is in all six
  scans of HIP 103388, five weeks later and 139° away on the sky, OFF scans included. That strongly favours local interference
  (`REPORT.md` §5). It is kept out of the scorecard.
- The other 4 unexplained ones were not re-detected, and we could not run a candidate-strength injection for them, so we don't know if
  we could have seen them. Our secondary track check does see a line near three of them, including MLc8 at the frequency and drift Margot
  et al. 2023 report.
- BLC1 is RFI SECURE: there are peaks near the companions Sheikh et al. 2021 predicted at 712, 856 and 1062 MHz in one ON scan.
- 22 signals were not scored: 18 with no public data our queries found, 3 not run, and P24-06, whose public data our catalog step
  missed (the round-3 referee found it). For those we only checked the published frequency against known interference bands.

**The verdicts depend on choices.** With the frozen default OFF threshold (6.0 instead of the calibrated 3.8), three change. If a
recurrence on another target must also match the candidate's drift, seven change (`REPORT.md` §4.4).

**The pipeline missed weak signals, as Choza et al. 2024 already showed.** turboSETI with BL's event filter, as we ran it, found none of 1,235 injected signals in our ON-only grid
at setigen S/N 8 to 25, and 41% at S/N 50. Its noise estimate includes the bandpass, the bias Choza et al. 2024 measured (a turboSETI
S/N of 10 behaves like a true S/N of about 33). The referee showed that flattening the bandpass first helps a
lot, so this is about our configuration, not turboSETI in general. Our Phase 2 re-search of 33 random archive windows found nothing and
also missed all 15 sealed injections. By our own rule that method is not validated, so it says nothing about what the archive holds.

## What this is and isn't

- **It is not peer-reviewed.** An AI referee checked it blind in a clean room (see `referee/`). No human radio astronomer has reviewed it.
- **UNEXPLAINED does not mean artificial.** It means this battery found no interference indicator.
- **Most of this agrees with earlier work:** Margot et al. 2023 for Ma's signals (Pardo et al. 2025 also revisit them, as a recovery
  comparison), Sheikh et al. 2021 for BLC1, and the original authors for the rest. cold-case-seti had already run one written rule set
  over Ma's 8, BLC1, Price 2020's follow-up list and Painter's six, with hidden test signals in the survey data, and it calls P24-06 local and P24-02/03 local
  outside its rules. What's new here is the Enriquez and Traas events and Price's published example events scored one by one, and the frozen band test.
  See `PRIOR_ART.md` (corrected in v1.0.2).

## Files

`REPORT.md` (full report), `FREEZE.md` and `FREEZE_AMENDMENTS.md` (pre-registration and amendments), `GIT_HISTORY.txt` (commit times),
`results/scorecard.csv` (one row per candidate, with the evidence for each verdict), `results/cand/` (per-candidate measurements),
`src/` (code), `data/fetch_log.csv` (every archive window read). Reproduction commands are in `REPORT.md` §7.

## Credits

Data: Breakthrough Listen Open Data Archive (Green Bank Telescope; Parkes/Murriyang). Check the archive's terms for the data themselves.
Tools: turboSETI, blimpy, setigen, astropy. AI agents (Claude, with a Codex referee) did the analysis; I directed it.

Licence for this repository's text, code and derived tables: CC-BY-4.0.
