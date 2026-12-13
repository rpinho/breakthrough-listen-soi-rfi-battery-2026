"""Markdown tables for REPORT.md from results/scorecard.csv (prints to stdout)."""
import os
import pandas as pd
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
d = pd.read_csv(os.path.join(R, "scorecard.csv"))
def f(x, n=1):
    return "" if pd.isna(x) else (f"{x:.{n}f}" if isinstance(x, float) else str(x))
print("| ID | Target | f (MHz) | T1a | OFF max S/N | T4 max S/N | T2 | T3 band | Verdict | Basis | Flags | Authors |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for _, r in d.iterrows():
    print(f"| {r.cand_id} | {r.target} | {r.f_pub_mhz:.6f} | {f(r.T1a)} | {f(r.T1b_off_max_snr)} | {f(r.T4_max_snr)} | "
          f"{f(r.T2)} | {f(r.T3_in_rfi_band)} | **{r.verdict}** | {f(r.verdict_basis)} | {f(r["flags"])} | {f(r.authors_verdict)} |")
