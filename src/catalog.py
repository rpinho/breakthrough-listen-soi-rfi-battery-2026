"""Match each literature candidate to its archive cadence (6 scans) and its T4 pool of other-target scans."""
import json, os, sys, time
import numpy as np
import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "http://seti.berkeley.edu/opendata/api/query-files"
CACHE = os.path.join(ROOT, "data", "api_cache")
os.makedirs(CACHE, exist_ok=True)
BANDS = {"L": (1100, 1900), "S": (1800, 2800), "C": (3900, 8100), "X": (7800, 11600)}


def q(params):
    key = "_".join(f"{k}={v}" for k, v in sorted(params.items())).replace("/", "_").replace("%", "pct")
    path = os.path.join(CACHE, key + ".json")
    if os.path.exists(path):
        return json.load(open(path))
    for attempt in range(4):
        try:
            r = requests.get(API, params=params, timeout=120)
            d = r.json()
            break
        except Exception:
            time.sleep(5 * (attempt + 1))
    else:
        raise RuntimeError(f"API failed {params}")
    json.dump(d, open(path, "w"))
    return d


def band_of(cf):
    for b, (lo, hi) in BANDS.items():
        if lo <= cf <= hi:
            return b
    return "?"


def scans(target, telescope, t0=None, t1=None):
    p = {"target": target, "telescopes": telescope.lower(), "file-types": "hdf5", "grades": "fine", "limit": 500}
    if t0 is not None:
        p["time-start"] = round(t0, 5); p["time-end"] = round(t1, 5)
    d = q(p)
    rows = d.get("data", [])
    df = pd.DataFrame(rows)
    if len(df):
        df = df[df.url.str.contains(r"\.0000\.h5$|_fine\.h5$", regex=True)].copy()
        df["band"] = df.center_freq.apply(band_of)
        df = df.sort_values("mjd").drop_duplicates("url").reset_index(drop=True)
    return df, len(rows)


def cadence_around(sess, target, anchor_idx):
    """sess: all scans in a session (sorted). Return the ABACAD cadence containing sess row anchor_idx."""
    on_idx = [i for i in range(len(sess)) if sess.target.iloc[i] == target]
    # group ON scans into triplets separated by exactly one other scan
    for k in range(len(on_idx) - 2):
        a, b, c = on_idx[k:k + 3]
        if b - a == 2 and c - b == 2 and anchor_idx in (a, b, c) and c + 1 < len(sess):
            rows = [a, a + 1, b, b + 1, c, c + 1]
            if all(sess.target.iloc[r] != target for r in (a + 1, b + 1, c + 1)):
                return rows, "ABACAD"
    return None, "NO_ABACAD"


def match(row):
    tel = row.telescope
    out = dict(cand_id=row.cand_id, target=row.target, telescope=tel, receiver=row.receiver)
    if tel != "GBT":
        out["status"] = "NON_GBT_HANDLED_SEPARATELY"
        return out
    tgt, n = scans(row.target, tel)
    if not len(tgt):
        out["status"] = "NO_PUBLIC_DATA"; return out
    tgt = tgt[tgt.band == row.receiver]
    if not len(tgt):
        out["status"] = "NO_PUBLIC_DATA_IN_BAND"; return out
    anchors = []
    if isinstance(row.scan_id, str) and row.scan_id:
        hit = tgt[tgt.url.str.contains(row.scan_id)]
        anchors = list(hit.mjd)
    elif not pd.isna(row.mjd_pub):
        m = float(row.mjd_pub)
        if m == int(m):  # integer MJD only: all scans that day
            anchors = list(tgt[(tgt.mjd >= m) & (tgt.mjd < m + 1)].mjd)
        else:
            d = (tgt.mjd - m).abs()
            # scan start within 330 s before the event time, else nearest within 0.02 d
            ok = tgt[(tgt.mjd <= m + 1e-6) & (m - tgt.mjd < 330 / 86400)]
            anchors = list(ok.mjd) if len(ok) else list(tgt[d < 0.02].mjd)
    else:
        anchors = list(tgt.mjd)
    if not anchors:
        out["status"] = "NO_MATCHING_SCAN"; return out
    cads = []
    seen = set()
    for am in anchors:
        allsess, nraw = scans("%", tel, am - 2, am + 2)
        if nraw >= 500:
            allsess, nraw = scans("%", tel, am - 1, am + 1)
        allsess = allsess[allsess.band == row.receiver].reset_index(drop=True)
        ia = int(np.argmin((allsess.mjd - am).abs()))
        rows, kind = cadence_around(allsess, row.target, ia)
        if rows is None:
            continue
        key = tuple(allsess.url.iloc[rows])
        if key in seen:
            continue
        seen.add(key)
        cad = allsess.iloc[rows]
        cad_urls = set(cad.url)
        t_mid = cad.mjd.mean()
        pool = allsess[(allsess.target != row.target) & (~allsess.url.isin(cad_urls))].copy()
        pool["dt"] = (pool.mjd - t_mid).abs()
        pool = pool[pool.dt <= 2].sort_values("dt").head(12)
        cads.append(dict(kind=kind, scans=cad[["target", "mjd", "url", "md5sum", "ra", "decl", "size"]].to_dict("records"),
                         t4_pool=pool[["target", "mjd", "url", "md5sum", "ra", "decl"]].to_dict("records"),
                         n_session_scans=int(len(allsess))))
    if len(cads) > 3:
        cads = cads[:3]
    out["cadences"] = cads
    out["status"] = "OK" if cads else "NO_ABACAD_CADENCE"
    return out


def add_parkes():
    lit = pd.read_csv(os.path.join(ROOT, "data", "candidates_literature.csv"))
    path = os.path.join(ROOT, "data", "cadences.json")
    res = json.load(open(path))
    for i, m in enumerate(res):
        r = lit[lit.cand_id == m["cand_id"]].iloc[0]
        if r.telescope == "Parkes" and r.cand_id.startswith("P20"):
            res[i] = match_parkes(r)
            print(r.cand_id, res[i]["status"], [len(c["t4_pool"]) for c in res[i].get("cadences", [])])
    json.dump(res, open(path, "w"), indent=1)


def match_parkes(row, max_cad=3):
    """A3.3: Parkes BL products: ON = <target>_S_, OFF = <target>_R_; cadence = 6 consecutive alternating scans."""
    out = dict(cand_id=row.cand_id, target=row.target, telescope="Parkes", receiver=row.receiver)
    d = q({"target": row.target, "telescopes": "parkes", "file-types": "hdf5", "grades": "fine", "limit": 500})
    df = pd.DataFrame(d.get("data", []))
    if not len(df):
        out["status"] = "NO_PUBLIC_DATA"; return out
    df = df[df.url.str.endswith("_fine.h5")].sort_values("mjd").reset_index(drop=True)
    f = float(row.f_pub_mhz)
    df = df[(df.center_freq - 350 <= f) & (df.center_freq + 350 >= f)].reset_index(drop=True)
    df["sr"] = df.url.str.extract(r"_([SR])_fine\.h5$")[0]
    cads, i = [], 0
    while i + 5 < len(df) and len(cads) < max_cad:
        blk = df.iloc[i:i + 6]
        if list(blk.sr) == list("SRSRSR") and (blk.mjd.diff().dropna() < 600 / 86400).all():
            t_mid = blk.mjd.mean()
            sess = pd.DataFrame(q({"target": "%", "telescopes": "parkes", "file-types": "hdf5", "grades": "fine",
                                   "limit": 500, "time-start": round(t_mid - 0.1, 5),
                                   "time-end": round(t_mid + 0.1, 5)}).get("data", []))
            pool = pd.DataFrame()
            if len(sess):
                base = sess.target.str.replace(r"_[SR]$", "", regex=True)          # A6: Parkes _S/_R suffixes
                sess = sess[sess.url.str.endswith("_fine.h5") & (base != row.target) & (~sess.url.isin(set(blk.url)))]
                sess = sess[(sess.center_freq - 350 <= f) & (sess.center_freq + 350 >= f)].copy()
                sess["dt"] = (sess.mjd - t_mid).abs()
                pool = sess.sort_values("dt").head(12)
            cads.append(dict(kind="SRSRSR", scans=blk[["target", "mjd", "url", "md5sum", "ra", "decl", "size"]].to_dict("records"),
                             t4_pool=pool[["target", "mjd", "url", "md5sum", "ra", "decl"]].to_dict("records") if len(pool) else [],
                             n_session_scans=int(len(sess)) if len(sess) else 0))
            i += 6
        else:
            i += 1
    out["cadences"] = cads
    out["status"] = "OK" if cads else "NO_SRSRSR_CADENCE"
    return out


if __name__ == "__main__":
    lit = pd.read_csv(os.path.join(ROOT, "data", "candidates_literature.csv"))
    res = []
    for _, r in lit.iterrows():
        try:
            m = match(r)
        except Exception as e:
            m = dict(cand_id=r.cand_id, status=f"ERROR {e}")
        print(m["cand_id"], m["status"], len(m.get("cadences", [])),
              [len(c["t4_pool"]) for c in m.get("cadences", [])], flush=True)
        res.append(m)
    json.dump(res, open(os.path.join(ROOT, "data", "cadences.json"), "w"), indent=1)
    add_parkes()   # Parkes 10 cm cadences (A3), written into cadences.json
