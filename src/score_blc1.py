"""BLC1 measurements (FREEZE + A3.2). Writes results/cand/BLC1.json. No verdicts here."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import pandas as pd
import requests
import blio, inject, track, turbo
from earth_drift import earth_drift_hz_s
from catalog import q

ROOT = blio.ROOT
F0, D0, SNR0 = 982.002571, 0.038, 17.956
FLO, FHI = 982.0024, 982.0028
COMP = {"712": 712.00203, "856": 856.00232, "1062": 1062.00273}
NODE = {"712": "blc01", "856": "blc02", "1062": "blc03"}
RA = 15 * (14 + 29 / 60 + 42.949 / 3600)
DEC = -(61 + 59 / 60 + 53.84 / 3600)
MAXD = 4.0
N = 2 ** 17  # 0.5 MHz slice (memory guard); window is centred on 982.0 MHz


def day_scans():
    rows = []
    for t0, t1 in [(58602.40, 58602.62), (58602.62, 58602.80), (58602.80, 58603.05)]:
        d = q({"target": "%", "telescopes": "parkes", "limit": 500, "time-start": t0, "time-end": t1})
        rows += d.get("data", [])
    df = pd.DataFrame(rows).drop_duplicates("url")
    df = df[df.url.str.contains("/blc03/") & df.url.str.endswith(".fil")].sort_values("mjd").reset_index(drop=True)
    return df


def load(url, md5, size, fc, half, wdir, n_exact=None, turbo_on=True):
    p = blio.fetch_fil_window(url, fc, half_mhz=half, md5=md5, tag="BLC1", size=size)
    x, a = blio.read_local(p)
    if n_exact:
        i0 = int(round((fc - a["fch1"]) / a["foff"])) - n_exact // 2
        x = np.ascontiguousarray(x[:, i0:i0 + n_exact])
        a["fch1"] = a["fch1"] + i0 * a["foff"]
        p2 = p.replace(".h5", f".n{n_exact}.h5")
        if not os.path.exists(p2):
            blio.write_h5(p2, x, a)
        p = p2; a["nchans"] = n_exact
    out = dict(path=p, x=x, a=a, tstart=a["tstart"], tmid=a["tstart"] + x.shape[0] * a["tsamp"] / 2 / 86400,
               T=x.shape[0] * a["tsamp"])
    if turbo_on:
        out["dat"] = turbo.find_doppler(p, wdir, max_drift=MAXD, snr=10.0, n_coarse=1)
        out["hits"] = turbo.read_dat(out["dat"])
    return out


def main():
    wdir = os.path.join(blio.WORK, "turbo", "BLC1"); os.makedirs(wdir, exist_ok=True)
    df = day_scans()
    on = df[(df.target == "PROXCEN_S") & (df["size"] > 1e10)]
    on = on[(on.mjd > 58602.5) & (on.mjd < 58602.8)]
    t_first, t_last = on.mjd.min(), on.mjd.max() + 0.025
    off = df[(df.target == "1421-490_S") & (df.mjd > t_first) & (df.mjd < t_last) & (df["size"] > 1e9)]
    pool = df[~df.target.str.startswith("PROXCEN") & ~df.target.str.startswith("1421-490") &
              ~df.target.str.contains("_ND") & (df["size"] > 1e9)].copy()
    tm = on.mjd.mean()
    pool["dt"] = (pool.mjd - tm).abs(); pool = pool.sort_values("dt").head(12)
    res = dict(cand_id="BLC1", on=list(on.url.str.split("/").str[-1]), off=list(off.url.str.split("/").str[-1]),
               pool=list(pool.url.str.split("/").str[-1]))
    S_on = [load(r.url, r.md5sum, r["size"], 982.0, 1.0, wdir, N) for _, r in on.iterrows()]
    S_off = [load(r.url, r.md5sum, r["size"], 982.0, 1.0, wdir, N) for _, r in off.iterrows()]
    df_hz = S_on[0]["a"]["foff"] * 1e6
    # T1a
    t1a = []; best = None
    for s, (_, r) in zip(S_on, on.iterrows()):
        h = s["hits"]
        hh = h[(h.Freq >= FLO - 0.002) & (h.Freq <= FHI + 0.002)] if len(h) else h
        row = dict(scan=r.url.split("/")[-1], n_hits=int(len(hh)))
        if len(hh):
            b = hh.loc[hh.SNR.idxmax()]
            row.update(f=float(b.Freq), drift=float(b.DriftRate), snr=float(b.SNR))
            if best is None or b.SNR > best["snr"]:
                best = dict(f=float(b.Freq), drift=float(b.DriftRate), snr=float(b.SNR), tstart=s["tstart"],
                            tmid=s["tmid"], scan=row["scan"])
        tr = track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], 982.0026, 0, 2400,
                             drift_search=MAXD)
        row.update(track_snr_wide=tr["snr"], track_f_wide=tr["f_mhz"], track_drift_wide=tr["drift"])
        t1a.append(row)
    res["T1a"] = dict(per_on=t1a, n_on=len(S_on), n_on_detected=sum(r["n_hits"] > 0 for r in t1a), ref=best)
    # T1b
    t1b = []
    for s, (_, r) in zip(S_off, off.iterrows()):
        if best:
            fexp = best["f"] + best["drift"] * (s["tmid"] - best["tstart"]) * 86400 / 1e6
            band = abs(best["drift"]) * 20 + 10 * abs(df_hz)
            trn = track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], fexp, best["drift"], band)
            trw = track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], fexp, 0, 2400,
                                  drift_search=MAXD)
            t1b.append(dict(scan=r.url.split("/")[-1], mode="narrow", f_expect=fexp, band_hz=band, snr=trn["snr"],
                            snr_wide_2400=trw["snr"], f_wide=trw["f_mhz"], drift_wide=trw["drift"]))
    res["T1b"] = t1b
    # T2
    ref_t = best["tmid"] if best else S_on[0]["tmid"]
    res["T2"] = dict(fdot_earth=earth_drift_hz_s(RA, DEC, ref_t, "Parkes", F0), fdot_obs=best["drift"] if best else None,
                     drift_step=abs(df_hz) / S_on[0]["T"], mjd=ref_t)
    # T4
    t4 = []
    for _, r in pool.iterrows():
        s = load(r.url, r.md5sum, r["size"], 982.0, 1.0, wdir, N, turbo_on=False)
        dt = abs(s["tmid"] - ref_t) * 86400
        dref = best["drift"] if best else D0
        band = min(3000.0, 1000.0 + abs(dref) * dt)
        fexp = (best["f"] + dref * (s["tmid"] - best["tstart"]) * 86400 / 1e6) if best else F0
        tr = track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], fexp, 0, band, drift_search=MAXD)
        t4.append(dict(target=r.target, scan=r.url.split("/")[-1], dt_s=dt, band_hz=band, snr=tr["snr"],
                       f_found=tr["f_mhz"], drift_found=tr["drift"]))
    res["T4"] = t4
    # Published identification: companions in ON scans that re-detect BLC1
    comp = []
    for s, (_, r), row in zip(S_on, on.iterrows(), t1a):
        if row["n_hits"] == 0:
            continue
        for k, fc in COMP.items():
            url = r.url.replace("/blc03/", f"/{NODE[k]}/").replace("/blc03_", f"/{NODE[k]}_")
            try:
                size = int(requests.head(url, timeout=60).headers["Content-Length"])
                c = load(url, r.md5sum if NODE[k] == "blc03" else "", size, fc, 0.05, wdir, turbo_on=False)
                tr = track.track_snr(c["x"], c["a"]["fch1"], c["a"]["foff"], c["a"]["tsamp"], fc, 0, 1000,
                                     drift_search=MAXD)
                comp.append(dict(scan=row["scan"], companion=k, f_pred=fc, snr=tr["snr"], f_found=tr["f_mhz"],
                                 drift_found=tr["drift"]))
            except Exception as e:
                comp.append(dict(scan=row["scan"], companion=k, error=str(e)))
    res["companions"] = comp
    # T6: per-scan recovery of BLC1-like signals (ON) and T1b recovery (OFF); signal-free positions
    rng = np.random.default_rng(982)
    a0 = S_on[0]["a"]; nc = N
    def positions(n, rng=rng):
        out = []
        tries = 0
        while len(out) < n and tries < 200000:
            tries += 1
            i = int(rng.integers(int(0.1 * nc), int(0.9 * nc)))
            f = a0["fch1"] + i * a0["foff"]
            if abs(f - F0) * 1e6 < 50e3 or abs(i - nc // 2) * abs(df_hz) < 20e3:
                continue
            if any(abs(f - g) * 1e6 < 5e3 for g in out):  # 0.5 MHz window: 5 kHz spacing (>1300 channels)
                continue
            out.append(f)
        return out
    pos = positions(40)
    t6 = []
    ratios = []
    for si, s in enumerate(S_on[:3]):
        for sn in (10, 25, 50):
            y = s["x"].copy()
            fs = pos[:10]
            for f in fs:
                inject.plant(y, s["a"], f, D0, sn, inplace=True)
            p = os.path.join(wdir, f"inj_on{si}_{sn}.h5"); blio.write_h5(p, y, s["a"])
            d = turbo.find_doppler(p, wdir, max_drift=MAXD, snr=10.0, n_coarse=1); h = turbo.read_dat(d)
            for f in fs:
                fst = f - D0 * (s["tmid"] - s["tstart"]) * 86400 / 1e6
                hh = h[(h.Freq - fst).abs() * 1e6 < 1000] if len(h) else h
                t6.append(dict(scan=si, snr=sn, recovered=bool(len(hh)), turbo_snr=float(hh.SNR.max()) if len(hh) else None))
                if len(hh):
                    ratios.append(float(hh.SNR.max()) / sn)
            os.remove(p)
    res["T6_on"] = t6
    rr = float(np.median(ratios)) if ratios else None
    res["snr_ratio_turbo_over_setigen"] = rr
    t6b = []
    for si, s in enumerate(S_off):
        for sn in (4, 6, 8, 10):
            y = s["x"].copy(); fs = pos[10:20]
            for f in fs:
                inject.plant(y, s["a"], f, D0, sn, inplace=True)
            for f in fs:
                tr = track.track_snr(y, s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], f, D0, abs(D0) * 20 + 10 * abs(df_hz))
                t6b.append(dict(scan=si, snr=sn, track_snr=tr["snr"]))
    res["T6_off_track"] = t6b
    if rr:
        sc = SNR0 / rr; t6c = []
        for si, s in enumerate(S_on):
            y = s["x"].copy(); fs = pos[20:40]
            for f in fs:
                inject.plant(y, s["a"], f, D0, sc, inplace=True)
            p = os.path.join(wdir, f"inj_c{si}.h5"); blio.write_h5(p, y, s["a"])
            d = turbo.find_doppler(p, wdir, max_drift=MAXD, snr=10.0, n_coarse=1); h = turbo.read_dat(d)
            for f in fs:
                fst = f - D0 * (s["tmid"] - s["tstart"]) * 86400 / 1e6
                hh = h[(h.Freq - fst).abs() * 1e6 < 1000] if len(h) else h
                t6c.append(dict(scan=si, recovered=bool(len(hh))))
            os.remove(p)
        res["T6_C"] = t6c; res["T6_C_snr_planted"] = sc
    sf = []
    for f in positions(6, rng=np.random.default_rng(983)):  # signal-free: un-injected data, own stream
        for s in S_on + S_off:
            d_ = float(rng.choice([0, 0.1, -0.1, 0.5, -0.5]))
            nar = track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], f, d_, abs(d_) * 20 + 10 * abs(df_hz))
            t4m = track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], f, 0, 3000.0, drift_search=MAXD)
            sf.append(dict(f=f, narrow=nar["snr"], t4=t4m["snr"]))
    res["signal_free"] = sf
    json.dump(res, open(os.path.join(ROOT, "results", "cand", "BLC1.json"), "w"), indent=1,
              default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("BLC1 done")


if __name__ == "__main__":
    main()
