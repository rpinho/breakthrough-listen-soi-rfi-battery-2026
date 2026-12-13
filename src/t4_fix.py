"""T4 recomputed from the cached pool windows with the time origin fixed (A5).
score.py extrapolated the reference frequency (turboSETI's frequency at the START of the best ON scan) from that
scan's MID-time, shifting the T4 band centre by drift x T/2 (up to ~580 Hz for P20-05). Here the extrapolation runs
from the start of the best ON scan to the mid-time of each pool scan, the convention track_snr expects.
Same band rule (min(3 kHz, 1 kHz + |drift| dt)), same drift search. Also records the found drift, so the
association can be judged (drift_consistent: within 3 drift steps or 20 % of the reference drift).
No network access. Writes results/t4_fixed.json."""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import pandas as pd
import blio, cache, track

ROOT = blio.ROOT


def main():
    lit = pd.read_csv(os.path.join(ROOT, "data", "candidates_literature.csv")).set_index("cand_id")
    out = {}
    for pth in sorted(glob.glob(os.path.join(ROOT, "results", "cand", "*.json"))):
        cid = os.path.basename(pth)[:-5]
        if cid == "BLC1":
            continue
        r = json.load(open(pth)); L = lit.loc[cid]
        d_pub = 0.0 if pd.isna(L.drift_pub_hz_s) else float(L.drift_pub_hz_s)
        f_pub = float(L.f_pub_mhz)
        res = []
        for ci, c in enumerate(r["cadences"]):
            best = c["T1a"]["ref"]
            # times of the cadence scans from the cached windows
            hdr = []
            for s in c["scans"]:
                x, a = blio.read_local(cache.window_for(s, f_pub))
                hdr.append(dict(tstart=a["tstart"], tmid=a["tstart"] + x.shape[0] * a["tsamp"] / 2 / 86400))
                del x
            if best:
                t_ref_start = hdr[best["scan"]]["tstart"]; t_ref_mid = hdr[best["scan"]]["tmid"]
                f_ref, dref = best["f"], best["drift"]
            else:
                t_ref_start = t_ref_mid = hdr[0]["tmid"]; f_ref, dref = f_pub, d_pub
            step = c["drift_step"]
            rows = []
            own = set(c["scans"])
            tgt0 = str(L.target)
            def base(name):   # Parkes targets carry _S (ON) / _R (OFF) suffixes
                return name[:-2] if name.endswith(("_S", "_R")) else name
            for t in c["T4"]:
                if "snr" not in t:
                    rows.append(dict(t)); continue
                if t["scan"] in own or base(t["target"]) == tgt0:   # A6: never compare a cadence with itself
                    rows.append(dict(target=t["target"], scan=t["scan"], excluded="scan of the cadence under test"))
                    continue
                x, a = blio.read_local(cache.window_for(t["scan"], f_ref))
                tmid = a["tstart"] + x.shape[0] * a["tsamp"] / 2 / 86400
                dt = abs(tmid - t_ref_mid) * 86400
                band = min(3000.0, 1000.0 + abs(dref) * dt)
                fexp = f_ref + (dref * (tmid - t_ref_start) * 86400 / 1e6 if best else 0.0)
                tr = track.track_snr(x, a["fch1"], a["foff"], a["tsamp"], fexp, 0, band, drift_search=c["max_drift"])
                del x
                cons = bool(np.isfinite(tr["drift"]) and abs(tr["drift"] - dref) <= max(3 * step, 0.2 * abs(dref)))
                rows.append(dict(target=t["target"], scan=t["scan"], dt_s=dt, band_hz=band, f_expect=fexp, snr=tr["snr"],
                                 f_found=tr["f_mhz"], drift_found=tr["drift"], drift_ref=dref, drift_consistent=cons,
                                 snr_old=t["snr"]))
            res.append(rows)
            print(cid, ci, round(max([q["snr"] for q in rows if "snr" in q], default=float("nan")), 1), flush=True)
        out[cid] = res
    json.dump(out, open(os.path.join(ROOT, "results", "t4_fixed.json"), "w"), indent=0)


if __name__ == "__main__":
    main()
