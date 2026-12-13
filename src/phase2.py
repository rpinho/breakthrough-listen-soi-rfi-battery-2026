"""Phase 2 (FREEZE section 6): blind re-search of a random sample of GBT L-band cadence-windows with sealed
injections.

  phase2.py sample   -> results/phase2/sample.json (archive metadata only)
  phase2.py prepare  -> fetch windows, plant sealed injections (results/phase2/SEALED_injections.json),
                        write the files the search reads (_work/phase2/<id>_s<k>.h5)
  phase2.py search   -> turboSETI + find_event_pipeline on every cadence-window; battery on every event.
                        Never opens SEALED_injections.json.
  phase2.py unseal   -> compare events with the sealed list (completeness), then verdicts.
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import pandas as pd
import requests
import blio, inject, track, turbo
from catalog import q, scans, cadence_around, band_of
from earth_drift import earth_drift_hz_s

ROOT = blio.ROOT
P2 = os.path.join(ROOT, "results", "phase2"); os.makedirs(P2, exist_ok=True)
W2 = os.path.join(blio.WORK, "phase2"); os.makedirs(W2, exist_ok=True)
NCH = 2 ** 20
N_WIN = 33  # <= 10 GB at ~50 MB per scan-window (FREEZE 6)
SEED = 20261213


def sample():
    rng = np.random.default_rng(SEED)
    targets = requests.get("http://seti.berkeley.edu/opendata/api/list-targets", timeout=120).json()
    hip = sorted({t for t in targets if t.upper().startswith("HIP") and "_" not in t})
    order = rng.permutation(len(hip))
    picked = []
    for i in order:
        if len(picked) >= N_WIN:
            break
        t = hip[i]
        df, _ = scans(t, "GBT")
        if not len(df):
            continue
        df = df[(df.band == "L") & (df.mjd >= 57388) & (df.mjd < 58849)]  # 2016-2019
        if not len(df):
            continue
        am = float(df.mjd.iloc[0])
        sess, nraw = scans("%", "GBT", am - 0.2, am + 0.2)
        sess = sess[sess.band == "L"].reset_index(drop=True)
        ia = int(np.argmin((sess.mjd - am).abs()))
        rows, kind = cadence_around(sess, sess.target.iloc[ia], ia)
        if rows is None:
            continue
        cad = sess.iloc[rows]
        # random whole coarse channel inside 1.10-1.90 GHz (header of the first scan)
        h = blio.header(cad.url.iloc[0])
        f = h["fch1"] + np.arange(0, h["nchans"], NCH) * h["foff"]
        fcen = f + (NCH / 2) * h["foff"]
        ok = np.where((np.minimum(f, f + NCH * h["foff"]) >= 1100) & (np.maximum(f, f + NCH * h["foff"]) <= 1900))[0]
        c = int(rng.choice(ok))
        others = sess[~sess.url.isin(set(cad.url)) & (sess.target != cad.target.iloc[0])].copy()
        others["dt"] = (others.mjd - cad.mjd.mean()).abs()
        picked.append(dict(win_id=f"P2-{len(picked)+1:02d}", target=cad.target.iloc[0], chunk=c,
                           f_center=float(fcen[c]),
                           scans=cad[["target", "mjd", "url", "md5sum", "ra", "decl"]].to_dict("records"),
                           t4_pool=others.sort_values("dt").head(12)[["target", "mjd", "url", "md5sum", "ra", "decl"]].to_dict("records")))
        print(picked[-1]["win_id"], t, round(picked[-1]["f_center"], 3), flush=True)
    json.dump(picked, open(os.path.join(P2, "sample.json"), "w"), indent=1)


def prepare():
    S = json.load(open(os.path.join(P2, "sample.json")))
    rng = np.random.default_rng(SEED + 1)
    sealed = []
    for w in S:
        sc = []
        for s in w["scans"]:
            p = blio.fetch_window(s["url"], w["f_center"], half_mhz=0.01, md5=s["md5sum"], tag=w["win_id"])
            x, a = blio.read_local(p)
            sc.append((x, a))
        inj = None
        if rng.random() < 0.5:
            a0 = sc[0][1]
            while True:
                i = int(rng.integers(int(0.1 * NCH), int(0.9 * NCH)))
                if abs(i - NCH // 2) * abs(a0["foff"]) * 1e6 > 20e3:
                    break
            f0 = a0["fch1"] + i * a0["foff"]
            inj = dict(win_id=w["win_id"], f0=float(f0), drift=float(rng.uniform(-4, 4)), snr=float(rng.uniform(8, 40)),
                       t0=a0["tstart"])
        for k, (x, a) in enumerate(sc):
            y = x
            if inj and k in (0, 2, 4):
                tm = a["tstart"] + x.shape[0] * a["tsamp"] / 2 / 86400
                fm = inj["f0"] + inj["drift"] * (tm - inj["t0"]) * 86400 / 1e6
                y = inject.plant(x, a, fm, inj["drift"], inj["snr"])
            blio.write_h5(os.path.join(W2, f"{w['win_id']}_s{k}.h5"), y, a)
        sealed.append(inj if inj else dict(win_id=w["win_id"], none=True))
        print(w["win_id"], "prepared", flush=True)
    json.dump(sealed, open(os.path.join(P2, "SEALED_injections.json"), "w"), indent=1)


def search():
    S = json.load(open(os.path.join(P2, "sample.json")))
    out = []
    for w in S:
        wd = os.path.join(W2, "turbo", w["win_id"]); os.makedirs(wd, exist_ok=True)
        h5s = [os.path.join(W2, f"{w['win_id']}_s{k}.h5") for k in range(6)]
        dats = [turbo.find_doppler(p, wd, max_drift=4.0, snr=10.0, n_coarse=1) for p in h5s]
        hits = [turbo.read_dat(d) for d in dats]
        ev = turbo.events(h5s, dats, wd, filter_threshold=3, tag=w["win_id"])
        X = [blio.read_local(p) for p in h5s]
        tst = [a["tstart"] for _, a in X]; tmd = [a["tstart"] + x.shape[0] * a["tsamp"] / 2 / 86400 for x, a in X]
        df_hz = abs(X[0][1]["foff"]) * 1e6
        evs = []
        if len(ev):
            # one entry per event group (turboSETI reports one row per ON hit)
            ev = ev.sort_values("SNR", ascending=False)
            used = []
            for _, e in ev.iterrows():
                if any(abs(e["Freq"] - u) * 1e6 < 2000 for u in used):
                    continue
                used.append(e["Freq"])
                k = int(np.argmin([abs(e["MJD"] - t) for t in tst]))
                f, d = float(e["Freq"]), float(e["DriftRate"])
                t1b = []
                for j in (1, 3, 5):
                    x, a = X[j]
                    fexp = f + d * (tmd[j] - tst[k]) * 86400 / 1e6
                    t1b.append(track.track_snr(x, a["fch1"], a["foff"], a["tsamp"], fexp, d, abs(d) * 20 + 10 * df_hz)["snr"])
                fe = earth_drift_hz_s(w["scans"][0]["ra"], w["scans"][0]["decl"], tmd[k], "GBT", f)
                t4 = []
                for p in w["t4_pool"]:
                    try:
                        pp = blio.fetch_window(p["url"], w["f_center"], half_mhz=0.01, md5=p["md5sum"], tag=w["win_id"] + "_T4")
                        x, a = blio.read_local(pp)
                        tm = a["tstart"] + x.shape[0] * a["tsamp"] / 2 / 86400
                        dt = abs(tm - tmd[k]) * 86400
                        band = min(3000.0, 1000.0 + abs(d) * dt)
                        fexp = f + d * (tm - tst[k]) * 86400 / 1e6
                        t4.append(dict(target=p["target"], snr=track.track_snr(x, a["fch1"], a["foff"], a["tsamp"], fexp, 0, band, drift_search=4.0)["snr"]))
                    except Exception as ex:
                        t4.append(dict(target=p["target"], error=str(ex)))
                evs.append(dict(f=f, drift=d, snr=float(e["SNR"]), scan=k, T1b=t1b, fdot_earth=fe,
                                drift_step=df_hz / (X[0][0].shape[0] * X[0][1]["tsamp"]), T4=t4))
        out.append(dict(win_id=w["win_id"], target=w["target"], f_center=w["f_center"], n_hits=[int(len(h)) for h in hits],
                        n_f3_rows=int(len(ev)), events=evs))
        print(w["win_id"], "events", len(evs), flush=True)
    json.dump(out, open(os.path.join(P2, "search.json"), "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))


def unseal():
    from verdict import in_rfi_band
    th = json.load(open(os.path.join(ROOT, "results", "thresholds.json")))
    thn, th4 = th["T1b_narrow"]["used"], th["T4"]["used"]
    sealed = {s["win_id"]: s for s in json.load(open(os.path.join(P2, "SEALED_injections.json")))}
    res = json.load(open(os.path.join(P2, "search.json")))
    rows, inj_rows = [], []
    for w in res:
        s = sealed[w["win_id"]]
        matched_inj = False
        for e in w["events"]:
            is_inj = False
            if not s.get("none"):
                fexp = s["f0"] + s["drift"] * 0  # f0 is at first ON start; event freq is at its scan start
                # compare at the event's scan start
                is_inj = abs(e["drift"] - s["drift"]) < 0.5 and abs(e["f"] - s["f0"]) * 1e6 < 1000 + abs(s["drift"]) * 2000
            matched_inj |= is_inj
            zero = abs(e["drift"]) < e["drift_step"] and abs(e["fdot_earth"]) >= 3 * e["drift_step"]
            bands = in_rfi_band(e["f"], "GBT")
            offmax = max(e["T1b"]); t4max = max([t["snr"] for t in e["T4"] if "snr" in t], default=np.nan)
            sec = (["OFF_PRESENT"] if offmax >= thn else []) + (["RECURS"] if np.isfinite(t4max) and t4max >= th4 else [])
            ind = (["ZERO_DRIFT"] if zero else []) + (["IN_RFI_BAND"] if bands else []) + (["OFF_NEAR_MISS"] if 4 <= offmax < thn else [])
            v = "RFI SECURE" if sec else ("RFI LIKELY" if ind else "UNEXPLAINED")
            rows.append(dict(win_id=w["win_id"], target=w["target"], f=e["f"], drift=e["drift"], snr=e["snr"],
                             off_max=offmax, t4_max=t4max, fdot_earth=e["fdot_earth"], in_rfi_band="; ".join(bands),
                             planted=is_inj, verdict=v, basis="+".join(sec or ind) or "none"))
        if not s.get("none"):
            inj_rows.append(dict(win_id=w["win_id"], snr=s["snr"], drift=s["drift"], recovered=matched_inj))
    ev = pd.DataFrame(rows); inj = pd.DataFrame(inj_rows)
    ev.to_csv(os.path.join(P2, "phase2_events.csv"), index=False); inj.to_csv(os.path.join(P2, "phase2_injections.csv"), index=False)
    sel = inj[(inj.snr >= 15) & (inj.drift.abs() <= 2)] if len(inj) else inj
    summ = dict(n_windows=len(res), n_injected=int(len(inj)), n_recovered=int(inj.recovered.sum()) if len(inj) else 0,
                gate_n=int(len(sel)), gate_recovery=float(sel.recovered.mean()) if len(sel) else None,
                gate_pass=bool(len(sel) and sel.recovered.mean() >= 0.8),
                events_total=int(len(ev)), events_real=int((~ev.planted).sum()) if len(ev) else 0,
                verdicts_real=ev[~ev.planted].verdict.value_counts().to_dict() if len(ev) else {})
    json.dump(summ, open(os.path.join(P2, "phase2_summary.json"), "w"), indent=1)
    print(json.dumps(summ, indent=1)); print(ev.to_string()); print(inj.to_string())


if __name__ == "__main__":
    {"sample": sample, "prepare": prepare, "search": search, "unseal": unseal}[sys.argv[1]]()
