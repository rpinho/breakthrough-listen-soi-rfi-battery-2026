"""Phase 1 measurements per candidate (FREEZE sections 3-4, A1, A2). Writes results/cand/<id>.json.
No verdicts here: verdict.py applies thresholds calibrated on signal-free windows and injections."""
import json, os, sys, time, traceback
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import pandas as pd
import blio, inject, track, turbo
from earth_drift import earth_drift_hz_s

ROOT = blio.ROOT
OUT = os.path.join(ROOT, "results", "cand")
NCH = 2 ** 20
SNR_GRID = [8, 10, 15, 25, 50]
DRIFT_GRID = [0, 0.1, -0.1, 0.5, -0.5, 1, -1, 2, -2, 4, -4]


def tmid(a, nt):
    return a["tstart"] + nt * a["tsamp"] / 2 / 86400.0


def chan_of(a, f):
    return (f - a["fch1"]) / a["foff"]


def load_scan(url, md5, fc, tag, wdir, max_drift):
    p = blio.fetch_window(url, fc, half_mhz=0.2, md5=md5, tag=tag)
    x, a = blio.read_local(p)
    dat = turbo.find_doppler(p, wdir, max_drift=max_drift, snr=10.0, n_coarse=x.shape[1] // NCH)
    h = turbo.read_dat(dat)
    return dict(path=p, x=x, a=a, dat=dat, hits=h, tmid=tmid(a, x.shape[0]), tstart=a["tstart"],
                T=x.shape[0] * a["tsamp"])


def hits_near(h, f, tol_hz):
    if h is None or not len(h):
        return h.iloc[0:0] if h is not None else pd.DataFrame()
    return h[(h.Freq - f).abs() * 1e6 <= tol_hz]


def run_injection(sc, wdir, tag, specs, planted_scans, max_drift):
    """specs: list of dict(f0, drift, snr) with f0 = frequency at t0 = first ON scan start.
    Plant into scans in planted_scans (indices), run turboSETI + find_event_pipeline (f3).
    Injected arrays are written to disk and dropped right after the track checks (memory guard)."""
    t0 = sc[0]["tstart"]
    h5s, dats, hits_all = [], [], []
    ttrk_all = []
    for i, s in enumerate(sc):
        y = s["x"]
        if i in planted_scans:
            y = s["x"].copy()
            for sp in specs:
                fm = sp["f0"] + sp["drift"] * (s["tmid"] - t0) * 86400 / 1e6
                inject.plant(y, s["a"], fm, sp["drift"], sp["snr"], inplace=True)
        p = os.path.join(wdir, f"{tag}_s{i}.h5")
        blio.write_h5(p, y, s["a"])
        tt = []
        for sp in specs:
            fm = sp["f0"] + sp["drift"] * (s["tmid"] - t0) * 86400 / 1e6
            band = abs(sp["drift"]) * 20 + 10 * abs(s["a"]["foff"]) * 1e6
            tt.append(track.track_snr(y, s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], fm, sp["drift"], band)["snr"])
        ttrk_all.append(tt)
        del y
        d = turbo.find_doppler(p, wdir, max_drift=max_drift, snr=10.0, n_coarse=s["x"].shape[1] // NCH)
        h5s.append(p); dats.append(d); hits_all.append(turbo.read_dat(d))
    ev = turbo.events(h5s, dats, wdir, filter_threshold=3, tag=tag)
    res = []
    for n, sp in enumerate(specs):
        r = dict(sp)
        ok = False
        if len(ev):
            for _, e in ev.iterrows():
                fexp = sp["f0"] + sp["drift"] * (float(e["MJD"]) - t0) * 86400 / 1e6
                if abs(e["Freq"] - fexp) * 1e6 <= 1000 + abs(sp["drift"]) * 30:
                    ok = True; break
        r["f3_event"] = ok
        tsnr = []
        for i, s in enumerate(sc):
            fstart = sp["f0"] + sp["drift"] * (s["tstart"] - t0) * 86400 / 1e6
            hh = hits_near(hits_all[i], fstart, 1000 + abs(sp["drift"]) * 30)
            tsnr.append(float(hh.SNR.max()) if len(hh) else None)
        r["turbo_snr_by_scan"] = tsnr
        r["track_snr_by_scan"] = [ttrk_all[i][n] for i in range(len(sc))]
        res.append(r)
    for p in h5s:
        try:
            os.remove(p)
        except OSError:
            pass
    return res


def pick_positions(sc, avoid_f, n, rng, min_sep_hz=20e3):
    a = sc[0]["a"]; nc = sc[0]["x"].shape[1]
    df = abs(a["foff"]) * 1e6
    allhits = pd.concat([s["hits"] for s in sc if len(s["hits"])]) if any(len(s["hits"]) for s in sc) else None
    cands = []
    for _ in range(20000):
        if len(cands) >= n:
            break
        i = rng.integers(0, nc)
        c = i % NCH
        if c < 0.1 * NCH or c > 0.9 * NCH or abs(c - NCH // 2) * df < 20e3:
            continue
        f = a["fch1"] + i * a["foff"]
        if any(abs(f - fa) * 1e6 < 50e3 for fa in avoid_f):
            continue
        if allhits is not None and ((allhits.Freq - f).abs() * 1e6 < 5e3).any():
            continue
        if any(abs(f - g) * 1e6 < min_sep_hz for g in cands):
            continue
        cands.append(f)
    return cands


def score_cadence(cand, cad, ci, wdir, rng):
    tel = cand["telescope"]
    f_pub = float(cand["f_pub_mhz"]); d_pub = float(cand["drift_pub_hz_s"]) if not pd.isna(cand["drift_pub_hz_s"]) else 0.0
    f_tol = float(cand["f_tol_khz"]) * 1e3
    max_drift = max(4.0, 1.5 * abs(d_pub))
    scans = cad["scans"]
    sc = [load_scan(s["url"], s["md5sum"], f_pub, cand["cand_id"], wdir, max_drift) for s in scans]
    nt = sc[0]["x"].shape[0]
    a0 = sc[0]["a"]; df = abs(a0["foff"]) * 1e6; T = sc[0]["T"]
    dstep = df / T
    # anchor time
    t_anchor = sc[0]["tstart"]
    if isinstance(cand.get("scan_id"), str) and cand["scan_id"]:
        for s, meta in zip(sc, scans):
            if cand["scan_id"] in meta["url"]:
                t_anchor = s["tstart"]
    elif not pd.isna(cand.get("mjd_pub")) and float(cand["mjd_pub"]) != int(float(cand["mjd_pub"])):
        t_anchor = float(cand["mjd_pub"])
    out = dict(cadence_index=ci, scans=[m["url"].split("/")[-1] for m in scans],
               targets=[m["target"] for m in scans], max_drift=max_drift, drift_step=dstep, df_hz=df,
               nt=nt, T_obs=T)
    # ---- T1a
    t1a = []
    best = None
    for k in (0, 2, 4):
        s = sc[k]
        tol = f_tol + abs(d_pub) * (300 + abs(s["tstart"] - t_anchor) * 86400)
        hh = hits_near(s["hits"], f_pub, tol)
        row = dict(scan=k, tol_hz=tol, n_hits=int(len(hh)))
        if len(hh):
            b = hh.loc[hh.SNR.idxmax()]
            row.update(f=float(b.Freq), drift=float(b.DriftRate), snr=float(b.SNR))
            if best is None or b.SNR > best["snr"]:
                best = dict(f=float(b.Freq), drift=float(b.DriftRate), snr=float(b.SNR), scan=k)
        tr = track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], f_pub, 0.0, tol,
                             drift_search=max_drift)
        row["track_snr_wide"] = tr["snr"]; row["track_f_wide"] = tr["f_mhz"]; row["track_drift_wide"] = tr["drift"]
        t1a.append(row)
    n_on = sum(r["n_hits"] > 0 for r in t1a)
    out["T1a"] = dict(per_on=t1a, n_on_detected=n_on, value="yes" if n_on == 3 else ("partial" if n_on else "no"),
                      ref=best)
    # ---- T1b
    t1b = []
    for j in (1, 3, 5):
        s = sc[j]
        if best:
            ks = sc[best["scan"]]
            fexp = best["f"] + best["drift"] * (s["tmid"] - ks["tstart"]) * 86400 / 1e6
            band = abs(best["drift"]) * 20 + 10 * df
            trn = track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], fexp, best["drift"], band)
            trf = track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], fexp, 0, band,
                                  drift_search=max_drift)
            hh = hits_near(s["hits"], best["f"] + best["drift"] * (s["tstart"] - ks["tstart"]) * 86400 / 1e6, band + 1000)
            t1b.append(dict(scan=j, mode="narrow", f_expect=fexp, band_hz=band, snr=trn["snr"],
                            snr_free_drift=trf["snr"], turbo_hits_near=int(len(hh)),
                            turbo_max_snr=float(hh.SNR.max()) if len(hh) else None))
        else:
            tol = f_tol + abs(d_pub) * (300 + abs(s["tstart"] - t_anchor) * 86400)
            trw = track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], f_pub, 0, tol,
                                  drift_search=max_drift)
            t1b.append(dict(scan=j, mode="wide", f_expect=f_pub, band_hz=tol, snr=trw["snr"], f_found=trw["f_mhz"],
                            drift_found=trw["drift"]))
    out["T1b"] = t1b
    # ---- events (BL standard)
    ev = turbo.events([s["path"] for s in sc], [s["dat"] for s in sc], wdir, filter_threshold=3, tag=f"orig{ci}")
    evm = []
    if len(ev):
        for _, e in ev.iterrows():
            if abs(e["Freq"] - f_pub) * 1e6 <= f_tol + abs(d_pub) * 2000:
                evm.append(dict(f=float(e["Freq"]), drift=float(e["DriftRate"]), snr=float(e["SNR"])))
    out["f3_events_total"] = int(len(ev)); out["f3_events_matching"] = evm
    # ---- T2/T5
    ra, dec = scans[0]["ra"], scans[0]["decl"]
    ref_t = sc[best["scan"]]["tmid"] if best else sc[0]["tmid"]
    f_ref = best["f"] if best else f_pub
    fdotE = earth_drift_hz_s(ra, dec, ref_t, "Parkes" if tel == "Parkes" else "GBT", f_ref)
    out["T2"] = dict(ra_deg=ra, dec_deg=dec, mjd=ref_t, f_ref=f_ref, fdot_earth=fdotE,
                     fdot_obs=best["drift"] if best else None, drift_step=dstep)
    # ---- T4
    t4 = []
    for p in cad["t4_pool"]:
        try:
            s = load_scan(p["url"], p["md5sum"], f_pub, cand["cand_id"] + "_T4", wdir, max_drift)
        except Exception as e:
            t4.append(dict(target=p["target"], error=str(e))); continue
        dt = abs(s["tmid"] - ref_t) * 86400
        dref = best["drift"] if best else d_pub
        band = min(3000.0, 1000.0 + abs(dref) * dt)
        fexp = f_ref + (dref * (s["tmid"] - ref_t) * 86400 / 1e6 if best else 0.0)
        tr = track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], fexp, 0, band,
                             drift_search=max_drift)
        t4.append(dict(target=p["target"], scan=p["url"].split("/")[-1], dt_s=dt, band_hz=band, snr=tr["snr"],
                       f_found=tr["f_mhz"], drift_found=tr["drift"], ra=p["ra"], dec=p["decl"]))
        # signal-free T4-mode samples come from the same pool scans (random frequencies)
    out["T4"] = t4
    # ---- T6 injections
    avoid = [f_pub] + ([best["f"]] if best else [])
    pos = pick_positions(sc, avoid, 86, rng)
    cells = [(s_, d_) for s_ in SNR_GRID for d_ in DRIFT_GRID if abs(d_) <= max_drift]
    specsA = []; specsB = []
    for i in range(min(40, len(pos) // 2)):
        s_, d_ = cells[(i + 7 * ci + int(rng.integers(0, len(cells)))) % len(cells)]
        specsA.append(dict(f0=pos[i], drift=d_, snr=s_))
    for i in range(min(40, len(pos) // 2)):
        s_, d_ = cells[(i + 3 + int(rng.integers(0, len(cells)))) % len(cells)]
        specsB.append(dict(f0=pos[40 + i] if 40 + i < len(pos) else pos[i], drift=d_, snr=s_))
    out["T6_A"] = run_injection(sc, wdir, f"injA{ci}", specsA, (0, 2, 4), max_drift)
    out["T6_B"] = run_injection(sc, wdir, f"injB{ci}", specsB, (0, 1, 2, 3, 4, 5), max_drift)
    ratios = [t / r["snr"] for r in out["T6_A"] for t in r["turbo_snr_by_scan"][0::2] if t]
    rr = float(np.median(ratios)) if ratios else None
    out["snr_ratio_turbo_over_setigen"] = rr
    if not pd.isna(cand.get("snr_pub")) and rr:
        sn_c = float(cand["snr_pub"]) / rr
        d_c = best["drift"] if best else d_pub
        specsC = [dict(f0=pos[i], drift=d_c, snr=sn_c) for i in range(0, min(20, len(pos)))]
        out["T6_C"] = run_injection(sc, wdir, f"injC{ci}", specsC, (0, 2, 4), max_drift)
        out["T6_C_snr_planted"] = sn_c
    # ---- signal-free windows (6 positions) for false-alarm calibration
    sf = []
    free = pick_positions(sc, avoid + pos, 6, rng, min_sep_hz=30e3)
    for f in free:
        for i, s in enumerate(sc):
            d_ = float(rng.choice([0, 0.1, -0.1, 0.5, -0.5, 1, -1, 2, -2]))
            nar = track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], f, d_, abs(d_) * 20 + 10 * df)
            wid = track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], f, 0, f_tol + abs(d_pub) * 600,
                                  drift_search=max_drift)
            t4m = track.track_snr(s["x"], s["a"]["fch1"], s["a"]["foff"], s["a"]["tsamp"], f, 0, 3000.0,
                                  drift_search=max_drift)
            sf.append(dict(f=f, scan=i, narrow=nar["snr"], wide=wid["snr"], wide_band=f_tol + abs(d_pub) * 600,
                           t4=t4m["snr"]))
    out["signal_free"] = sf
    return out


def score(cid):
    lit = pd.read_csv(os.path.join(ROOT, "data", "candidates_literature.csv"))
    cads = {c["cand_id"]: c for c in json.load(open(os.path.join(ROOT, "data", "cadences.json")))}
    cand = lit[lit.cand_id == cid].iloc[0].to_dict()
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"{cid}.json")
    if os.path.exists(path):
        return path
    wdir = os.path.join(blio.WORK, "turbo", cid)
    os.makedirs(wdir, exist_ok=True)
    rng = np.random.default_rng(abs(hash(cid)) % (2 ** 32) if False else int.from_bytes(cid.encode(), "little") % (2 ** 32))
    res = dict(cand_id=cid, literature=cand, cadences=[])
    t = time.time()
    for ci, cad in enumerate(cads[cid].get("cadences", [])):
        res["cadences"].append(score_cadence(cand, cad, ci, wdir, rng))
    res["seconds"] = round(time.time() - t, 1)
    json.dump(res, open(path + ".part", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    os.replace(path + ".part", path)
    return path


if __name__ == "__main__":
    for cid in sys.argv[1:]:
        try:
            print(cid, score(cid), flush=True)
        except Exception:
            print(cid, "FAILED", flush=True); traceback.print_exc()
