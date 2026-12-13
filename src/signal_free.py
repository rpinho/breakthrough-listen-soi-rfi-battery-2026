"""Signal-free false-alarm samples for the track-check thresholds (FREEZE 4/T1b, A2.4-A2.6, A4).
The per-candidate scorer's own signal-free step returned no positions on GBT/Parkes (the injection positions
had filled the coarse channel), so this script redraws them from the cached, un-injected scan windows.
No network access: it reads only local windows and turboSETI .dat files. It never reads T1b/T4 values.
Writes results/signal_free.json."""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import pandas as pd
import blio, cache, track, turbo

ROOT = blio.ROOT
NCH = 2 ** 20
DRIFTS = [0, 0.1, -0.1, 0.5, -0.5, 1, -1, 2, -2, 4, -4]
N_POS = 6


def local(scan_name, cid, f_mhz):
    """The cached window of this scan that contains the candidate frequency, and its turboSETI hits (A5)."""
    p = cache.window_for(scan_name, f_mhz)
    return p, cache.dat_for(p, cid)


def main():
    lit = pd.read_csv(os.path.join(ROOT, "data", "candidates_literature.csv")).set_index("cand_id")
    out = []
    files = sorted(glob.glob(os.path.join(ROOT, "results", "cand", "*.json")))
    for n, pth in enumerate(files):
        cid = os.path.basename(pth)[:-5]
        if cid == "BLC1":
            continue
        r = json.load(open(pth)); L = lit.loc[cid]
        f_pub = float(L.f_pub_mhz); d_pub = 0.0 if pd.isna(L.drift_pub_hz_s) else float(L.drift_pub_hz_s)
        f_tol = float(L.f_tol_khz) * 1e3
        for ci, c in enumerate(r["cadences"]):
            rng = np.random.default_rng(20261213 + 1000 * n + ci)
            sc = []
            for s in c["scans"]:
                p, dat = local(s, cid, f_pub)
                x, a = blio.read_local(p)
                h = turbo.read_dat(dat)
                sc.append(dict(x=x, a=a, hits=h, tstart=a["tstart"], tmid=a["tstart"] + x.shape[0] * a["tsamp"] / 2 / 86400))
            a0 = sc[0]["a"]; nc = sc[0]["x"].shape[1]; df = abs(a0["foff"]) * 1e6
            max_drift = c["max_drift"]
            avoid = [f_pub] + ([c["T1a"]["ref"]["f"]] if c["T1a"]["ref"] else [])
            hits = pd.concat([s["hits"] for s in sc if len(s["hits"])]) if any(len(s["hits"]) for s in sc) else None
            pos = []
            for _ in range(20000):
                if len(pos) >= N_POS:
                    break
                i = int(rng.integers(0, nc)); cc = i % NCH
                if cc < 0.1 * NCH or cc > 0.9 * NCH or abs(cc - NCH // 2) * df < 20e3:
                    continue
                f = a0["fch1"] + i * a0["foff"]
                if any(abs(f - g) * 1e6 < 50e3 for g in avoid):
                    continue
                if hits is not None and ((hits.Freq - f).abs() * 1e6 < 5e3).any():
                    continue
                if any(abs(f - g) * 1e6 < 30e3 for g in pos):
                    continue
                pos.append(f)
            for f in pos:
                d = float(rng.choice([v for v in DRIFTS if abs(v) <= max_drift]))
                nar, wid, t4 = [], [], []
                for j in (1, 3, 5):   # T1b: OFF scans, reference = first ON scan start
                    s = sc[j]
                    fexp = f + d * (s["tmid"] - sc[0]["tstart"]) * 86400 / 1e6
                    band = abs(d) * 20 + 10 * df
                    nar.append(track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], fexp, d, band)["snr"])
                    tol = f_tol + abs(d_pub) * (300 + abs(s["tstart"] - sc[0]["tstart"]) * 86400)
                    wid.append(track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], f, 0, tol,
                                               drift_search=max_drift)["snr"])
                for s in sc:          # T4 mode: 3 kHz band, drift searched, per scan
                    t4.append(track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], f, 0, 3000.0,
                                              drift_search=max_drift)["snr"])
                out.append(dict(cand=cid, cadence=ci, f=f, drift=d, narrow_by_off=nar, narrow_max=max(nar),
                                wide_by_off=wid, wide_max=max(wid), t4_by_scan=t4))
            del sc
            print(cid, ci, len(pos), flush=True)
    json.dump(out, open(os.path.join(ROOT, "results", "signal_free.json"), "w"), indent=0)
    print("positions", len(out))


if __name__ == "__main__":
    main()
