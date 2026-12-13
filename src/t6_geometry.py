"""T6 run A/B recovery split by file geometry (A5). Older GBT products (rev 1A) have 1,033,216 fine channels per
2.9297 MHz coarse channel (2.8355 Hz); newer ones 2^20 (2.7940 Hz). The scorer cut windows of 2^20 channels, which
for older files crosses a physical coarse-channel boundary (the DC spike and bandpass are not where turboSETI
expects them). Writes results/t6_by_geometry.csv."""
import glob, json, os
import pandas as pd
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
rows = []
for p in glob.glob(os.path.join(R, "cand", "*.json")):
    cid = os.path.basename(p)[:-5]
    r = json.load(open(p))
    for c in r.get("cadences", []):
        df = c["df_hz"]
        geo = "GBT rev1A (1,033,216 ch/coarse)" if abs(df - 2.8355) < 0.01 else ("2^20 ch/coarse (GBT newer or Parkes)" if abs(df - 2.794) < 0.01 else f"other df={df:.4f}")
        for kind in ("T6_A", "T6_B"):
            for inj in c.get(kind, []):
                rows.append(dict(cand=cid, geometry=geo, kind=kind, snr=inj["snr"], absdrift=abs(inj["drift"]), f3=inj["f3_event"],
                                 any_turbo_hit=any(t for t in inj["turbo_snr_by_scan"])))
d = pd.DataFrame(rows)
t = d.groupby(["kind", "geometry", "snr"]).agg(n=("f3", "size"), f3_events=("f3", "sum"), any_turbo_hit=("any_turbo_hit", "sum")).reset_index()
t.to_csv(os.path.join(R, "t6_by_geometry.csv"), index=False)
print(t.to_string())
print(d.groupby("geometry").cand.nunique())
