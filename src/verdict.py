"""Calibrate thresholds (FREEZE 4/T1b, A2.4, A2.5) on signal-free windows and injections, then apply the frozen
verdict rule (FREEZE 5). Step 1 (--calibrate) reads only signal_free and T6 fields and writes
results/thresholds.json. Step 2 (--verdict) reads thresholds.json and the measurements."""
import glob, json, os, sys
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "results")


def load_all():
    out = {}
    for p in sorted(glob.glob(os.path.join(R, "cand", "*.json"))):
        out[os.path.basename(p)[:-5]] = json.load(open(p))
    return out


def lowest_threshold(fa_vals, rec_vals, target_far=0.01, target_rec=0.90, start=None, grid=None):
    fa = np.asarray([v for v in fa_vals if v is not None and np.isfinite(v)])
    rec = np.asarray([v for v in rec_vals if v is not None and np.isfinite(v)]) if rec_vals is not None else None
    grid = grid if grid is not None else np.concatenate([np.round(np.arange(3.0, 30.0, 0.1), 2), np.arange(30.0, 2001.0, 1.0)])
    rows = []
    for th in grid:
        far = float((fa >= th).mean()) if len(fa) else np.nan
        r = float((rec >= th).mean()) if rec is not None and len(rec) else np.nan
        rows.append(dict(th=float(th), far=far, rec=r))
    df = pd.DataFrame(rows)
    ok = df[(df.far <= target_far) & ((df.rec >= target_rec) | df.rec.isna())]
    return df, (float(ok.th.min()) if len(ok) else None)


def calibrate():
    A = load_all()
    narrow, wide, t4, rec_off8 = [], [], [], []
    for cid, r in A.items():
        if cid == "BLC1":
            sfb = r["signal_free"]; per = len(r["T1a"].get("per_on", [])) + len(r["T1b"])  # ON then OFF per position
            per = per if per and len(sfb) % per == 0 else 13
            for k in range(0, len(sfb), per):   # max over the OFF scans of each position, as in T1b
                narrow.append(max(s["narrow"] for s in sfb[k + per - len(r["T1b"]): k + per]))
            t4 += [s["t4"] for s in r["signal_free"]]
            rec_off8 += [s["track_snr"] for s in r["T6_off_track"] if s["snr"] == 8]
            continue
        for c in r["cadences"]:
            for inj in c["T6_B"]:
                if inj["snr"] == 8:
                    rec_off8 += [inj["track_snr_by_scan"][j] for j in (1, 3, 5)]
    # GBT/Parkes signal-free samples (A4): one sample per window = max over the three OFF scans (T1b),
    # one per scan (T4, which compares each pool scan on its own)
    SF = json.load(open(os.path.join(R, "signal_free.json")))
    narrow += [s["narrow_max"] for s in SF]
    wide += [s["wide_max"] for s in SF]
    t4 += [v for s in SF for v in s["t4_by_scan"]]
    out = {}
    df_n, th_n = lowest_threshold(narrow, rec_off8)
    out["T1b_narrow"] = dict(frozen=6.0, far_at_6=float(df_n[df_n.th == 6.0].far.iloc[0]),
                             rec8_at_6=float(df_n[df_n.th == 6.0].rec.iloc[0]), lowest_meeting_both=th_n,
                             n_signal_free=len(narrow), n_recovery=len(rec_off8))
    out["T1b_narrow"]["used"] = 6.0 if (out["T1b_narrow"]["far_at_6"] <= 0.01 and out["T1b_narrow"]["rec8_at_6"] >= 0.9) else th_n
    df_w, th_w = lowest_threshold(wide, None)
    out["T1b_wide"] = dict(far_at_6=float(df_w[df_w.th == 6.0].far.iloc[0]), lowest_far_1pct=th_w, n=len(wide))
    out["T1b_wide"]["used"] = 6.0 if out["T1b_wide"]["far_at_6"] <= 0.01 else th_w
    df_4, th_4 = lowest_threshold(t4, None)
    out["T4"] = dict(far_at_10=float(df_4[df_4.th == 10.0].far.iloc[0]), lowest_far_1pct=th_4, n=len(t4))
    out["T4"]["used"] = 10.0 if out["T4"]["far_at_10"] <= 0.01 else th_4
    # T6 completeness tables
    rows = []
    for cid, r in A.items():
        if cid == "BLC1":
            continue
        for c in r["cadences"]:
            for kind in ("T6_A", "T6_B"):
                for inj in c.get(kind, []):
                    ts = [t for t in inj["turbo_snr_by_scan"] if t]
                    rows.append(dict(cand=cid, kind=kind, snr=inj["snr"], drift=inj["drift"], f3=inj["f3_event"],
                                     n_scans_turbo=len(ts), turbo_snr_med=float(np.median(ts)) if ts else None,
                                     off_track_max=max(inj["track_snr_by_scan"][j] for j in (1, 3, 5))))
    t6 = pd.DataFrame(rows)
    t6.to_csv(os.path.join(R, "t6_injections.csv"), index=False)
    A_ = t6[t6.kind == "T6_A"]; B_ = t6[t6.kind == "T6_B"]
    out["T6_A_completeness_by_snr"] = A_.groupby("snr").f3.mean().round(3).to_dict()
    out["T6_A_completeness_by_absdrift"] = A_.assign(ad=A_.drift.abs()).groupby("ad").f3.mean().round(3).to_dict()
    out["T6_B_false_pass_by_snr"] = B_.groupby("snr").f3.mean().round(3).to_dict()
    out["T6_counts"] = dict(A=int(len(A_)), B=int(len(B_)))
    pd.pivot_table(A_.assign(ad=A_.drift.abs()), index="snr", columns="ad", values="f3", aggfunc="mean").round(2).to_csv(
        os.path.join(R, "t6_completeness_grid.csv"))
    df_n.to_csv(os.path.join(R, "calib_T1b_narrow.csv"), index=False)
    df_w.to_csv(os.path.join(R, "calib_T1b_wide.csv"), index=False)
    df_4.to_csv(os.path.join(R, "calib_T4.csv"), index=False)
    json.dump(out, open(os.path.join(R, "thresholds.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


def in_rfi_band(f, tel):
    b = pd.read_csv(os.path.join(ROOT, "data", "rfi_bands.csv"))
    b = b[(b.telescope == "any") | (b.telescope == tel)]
    hit = b[(b.f_lo_mhz <= f) & (b.f_hi_mhz >= f)]
    return list(hit.name)


MISSED = {"P24-06": "public S-band cadence exists (AGBT17A_999_44 scans 0038-0043, found by referee round 3); "
                     "our catalog filtered by the L-band receiver label and missed it; not scored"}
T4FIX = None
T4_DRIFT_CONSISTENT = False


def verdict(override=None, out_name="scorecard.csv", quiet=False, t4_drift_consistent=False):
    global T4FIX, T4_DRIFT_CONSISTENT
    fp = os.path.join(R, "t4_fixed.json")
    T4FIX = json.load(open(fp))   # required (A5/A6): fail if the corrected T4 file is missing
    T4_DRIFT_CONSISTENT = t4_drift_consistent
    th = json.load(open(os.path.join(R, "thresholds.json")))
    thn, thw, th4 = th["T1b_narrow"]["used"], th["T1b_wide"]["used"], th["T4"]["used"]
    if override:
        thn, thw, th4 = override.get("narrow", thn), override.get("wide", thw), override.get("t4", th4)
    A = load_all()
    lit = pd.read_csv(os.path.join(ROOT, "data", "candidates_literature.csv"))
    cads = {c["cand_id"]: c for c in json.load(open(os.path.join(ROOT, "data", "cadences.json")))}
    rows = []
    for _, L in lit.iterrows():
        cid = L.cand_id
        row = dict(cand_id=cid, family=L.family, target=L.target, telescope=L.telescope, receiver=L.receiver,
                   f_pub_mhz=L.f_pub_mhz, drift_pub=L.drift_pub_hz_s, snr_pub=L.snr_pub, authors_verdict=L.authors_verdict,
                   source=L.source)
        flags = []
        r = A.get(cid)
        if r is None:
            st = cads.get(cid, {}).get("status", "NOT_RUN")
            row["data_status"] = "PUBLIC_DATA_NOT_SCORED" if st == "OK" else st
            if cid in MISSED:   # A7: public data exist but our catalog step missed them
                row["data_status"] = "PUBLIC_DATA_NOT_SCORED"; row["note"] = MISSED[cid]; st = "MISSED"
            bands = in_rfi_band(L.f_pub_mhz, L.telescope)
            row["T3_in_rfi_band"] = "; ".join(bands)
            if True:   # every candidate without measurements gets the literature-only tests
                flags.append("NO_PUBLIC_DATA" if st.startswith("NO_") else "NOT_RUN")
                row["verdict"] = "RFI LIKELY" if bands else "UNEXPLAINED"
                row["verdict_basis"] = ("IN_RFI_BAND (literature only)" if bands else "no measurements; literature-only tests found no indicator")
            row["flags"] = ";".join(flags)
            rows.append(row); continue
        row["data_status"] = "OK"
        if cid == "BLC1":
            ref = r["T1a"]["ref"]
            row.update(T1a=f'{r["T1a"]["n_on_detected"]}/{r["T1a"]["n_on"]} ON scans',
                       f_ref=ref["f"] if ref else None, drift_obs=ref["drift"] if ref else None)
            offmax = max([t["snr"] for t in r["T1b"]], default=np.nan)
            row["T1b_off_max_snr"] = offmax; row["T1b_threshold"] = thn
            t4max = max([t["snr"] for t in r["T4"]], default=np.nan)
            row["T4_max_snr"] = t4max; row["T4_threshold"] = th4
            row["T4_n_scans"] = len(r["T4"])
            fe, fo, st = r["T2"]["fdot_earth"], r["T2"]["fdot_obs"], r["T2"]["drift_step"]
            comp = pd.DataFrame(r.get("companions", []))
            reproduced = False
            if len(comp) and "snr" in comp:
                for sc, g in comp.groupby("scan"):
                    if (g.snr >= 10).sum() >= 2:
                        reproduced = True
            row["published_id_reproduced"] = reproduced
            ton = pd.DataFrame(r.get("T6_C", []))
            rec = float(ton.recovered.mean()) if len(ton) else None
        else:
            # pick cadence: re-detecting one, else first
            cs = r["cadences"]
            ci = next((i for i, c in enumerate(cs) if c["T1a"]["value"] != "no"), 0)
            c = cs[ci]
            ref = c["T1a"]["ref"]
            row.update(n_cadences=len(cs), cadence_used=ci, T1a=c["T1a"]["value"],
                       f_ref=ref["f"] if ref else None, drift_obs=ref["drift"] if ref else None,
                       snr_turbo=ref["snr"] if ref else None,
                       f3_event_matches=len(c["f3_events_matching"]))
            mode = c["T1b"][0]["mode"] if c["T1b"] else "none"
            offmax = max([t["snr"] for t in c["T1b"]], default=np.nan)
            thb = thn if mode == "narrow" else thw
            row.update(T1b_mode=mode, T1b_off_max_snr=offmax, T1b_threshold=thb)
            t4 = [t for t in T4FIX[cid][ci] if "snr" in t] if T4FIX else [t for t in c["T4"] if "snr" in t]
            if T4_DRIFT_CONSISTENT:
                t4 = [t for t in t4 if t.get("drift_consistent")]
            top = max(t4, key=lambda t: t["snr"]) if t4 else None
            row["T4_top"] = (f'{top["target"]} S/N {top["snr"]:.1f} drift {top["drift_found"]:+.3f} (ref {top["drift_ref"]:+.3f})'
                             if top and "drift_found" in top else "")
            row["T4_n_drift_consistent_over"] = sum(1 for t in t4 if t.get("drift_consistent") and t["snr"] >= th4)
            sec = [(p["track_snr_wide"], p["track_drift_wide"], p["track_f_wide"]) for p in c["T1a"]["per_on"]]
            row["T1a_secondary_track_snr"] = "; ".join(f"{a:.1f}" for a, _, _ in sec)
            row["T1a_secondary_track_drift"] = "; ".join(f"{b:+.3f}" for _, b, _ in sec)
            row["OFF_snr_by_scan"] = "; ".join(f'{t["snr"]:.2f}' for t in c["T1b"])
            t4max = max([t["snr"] for t in t4], default=np.nan)
            row.update(T4_max_snr=t4max, T4_threshold=th4, T4_n_scans=len(t4),
                       T4_targets_over=";".join(sorted({t["target"] for t in t4 if t["snr"] >= th4})))
            fe, fo, st = c["T2"]["fdot_earth"], c["T2"]["fdot_obs"], c["T2"]["drift_step"]
            reproduced = None
            tc = c.get("T6_C", [])
            rec = float(np.mean([x["f3_event"] for x in tc])) if tc else None
            thb_used = thb
        thb_used = row.get("T1b_threshold", thn)
        row.update(fdot_earth=fe, drift_step=st)
        bands = in_rfi_band(row["f_ref"] if row.get("f_ref") else L.f_pub_mhz, L.telescope)
        row["T3_in_rfi_band"] = "; ".join(bands)
        n_obs = None if fo is None else int(round(abs(fo) / st))   # turboSETI drifts are whole grid steps (A5)
        zero = fo is not None and n_obs == 0 and abs(fe) >= 3 * st
        if fo is None:
            t2 = "NA (not re-detected)"
        elif zero:
            t2 = "ZERO_DRIFT"
        elif abs(fo - fe) <= 3 * st:
            t2 = "CONSISTENT"
        else:
            t2 = "OTHER"
        row["T2"] = t2
        row["drift_ratio_obs_over_earth"] = (fo / fe) if (fo is not None and fe) else None
        row["drift_obs_steps"] = None if fo is None else (n_obs if fo >= 0 else -n_obs)
        row["T5_sign_match"] = (None if (fo is None or n_obs == 0 or abs(fe) < st) else bool(np.sign(fo) == np.sign(fe)))
        row["T6_C_recovery"] = rec
        off_present = np.isfinite(offmax) and offmax >= thb_used
        recurs = np.isfinite(row.get("T4_max_snr", np.nan)) and row["T4_max_snr"] >= th4
        indicators = []
        if zero: indicators.append("ZERO_DRIFT")
        if bands: indicators.append("IN_RFI_BAND")
        redet = (row.get("T1a") == "yes") or (cid == "BLC1" and r["T1a"]["n_on_detected"] > 0)
        if redet and np.isfinite(offmax) and 4.0 <= offmax < thb_used:
            indicators.append("OFF_NEAR_MISS")
        secure = []
        if off_present: secure.append("OFF_PRESENT")
        if recurs: secure.append("RECURS")
        if cid == "BLC1" and reproduced: secure.append("PUBLISHED_ID_REPRODUCED")
        if cid == "BLC1" and not reproduced:
            indicators.append("PUBLISHED_ID_NOT_REPRODUCED")
        if secure:
            v = "RFI SECURE"; basis = "+".join(secure)
        elif indicators:
            v = "RFI LIKELY"; basis = "+".join(indicators)
        else:
            v = "UNEXPLAINED"; basis = "no RFI indicator from the battery"
        not_redet = (row.get("T1a") == "no") or (cid == "BLC1" and r["T1a"]["n_on_detected"] == 0)
        if not_redet:
            if rec is None:
                flags.append("NOT_REDETECTED;RECOVERY_UNAVAILABLE")   # no candidate-strength trial (A5)
            elif rec >= 0.5:
                flags.append("NOT_REDETECTED")
            else:
                flags.append("UNTESTABLE")
        ev = []
        if off_present: ev.append(f"OFF max S/N {offmax:.2f} >= {thb_used}")
        if recurs: ev.append(f"T4 {row.get('T4_top') or row['T4_max_snr']}")
        if cid == "BLC1" and reproduced: ev.append("predicted companion screen passed (A3)")
        if not secure and indicators:
            ev.append(("in band: " + row["T3_in_rfi_band"]) if bands else "+".join(indicators))
        row.update(verdict=v, verdict_basis=basis, flags=";".join(flags), evidence="; ".join(ev))
        rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(R, out_name), index=False)
    if quiet:
        return df
    print(df[["cand_id", "data_status", "T1a", "T1b_off_max_snr", "T4_max_snr", "T2", "T3_in_rfi_band", "verdict",
              "verdict_basis", "flags"]].to_string())
    print(df.verdict.value_counts())
    return df


def sensitivity():
    """Not the frozen result: how verdicts move under other thresholds (reported in REPORT.md)."""
    base = verdict(quiet=True)
    SF = json.load(open(os.path.join(R, "signal_free.json")))
    b = load_all().get("BLC1", {})
    t4s = np.sort([v for s in SF for v in s["t4_by_scan"]] + [s["t4"] for s in b.get("signal_free", [])])[::-1]
    k = max(1, int(np.floor(len(t4s) * 0.01 / 12)))   # at most k exceedances (>=): per-scan FAR <= 1/12 %
    t4_pc = float(t4s[k - 1])                           # with 12 pool scans, about 1 % per candidate
    runs = {"T1b_narrow_6.0": dict(narrow=6.0), "T4_per_candidate_1pct": dict(t4=t4_pc),
            "T1b_6.0_and_T4_10": dict(narrow=6.0, t4=10.0)}
    rows = []
    runs["T4_drift_consistent_only"] = dict()
    for name, ov in runs.items():
        d = verdict(ov, out_name=f"sens_{name}.csv", quiet=True, t4_drift_consistent=(name == "T4_drift_consistent_only"))
        for (_, a), (_, b) in zip(base.iterrows(), d.iterrows()):
            if a.verdict != b.verdict:
                rows.append(dict(run=name, override=json.dumps(ov), cand_id=a.cand_id, frozen=a.verdict, sens=b.verdict,
                                 sens_basis=b.verdict_basis))
    out = pd.DataFrame(rows, columns=["run", "override", "cand_id", "frozen", "sens", "sens_basis"])
    out.to_csv(os.path.join(R, "sensitivity.csv"), index=False)
    print("T4 per-candidate-1% threshold", round(t4_pc, 2)); print(out.to_string())


if __name__ == "__main__":
    if "--calibrate" in sys.argv:
        calibrate()
    if "--sensitivity" in sys.argv:
        sensitivity()
    if "--verdict" in sys.argv:
        verdict()
