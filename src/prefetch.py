"""Prefetch every window Phase 1 (GBT/Parkes HDF5) and Phase 2 need, with a pool of small processes.
Same fetch function and cache paths as score.py / phase2.py, so scoring then reads local files."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from multiprocessing import Pool
import pandas as pd
import blio

ROOT = blio.ROOT


def job(args):
    url, md5, f, half, tag = args
    try:
        blio.fetch_window(url, f, half_mhz=half, md5=md5, tag=tag)
        return None
    except Exception as e:
        return f"{tag} {url} {e}"


def jobs():
    lit = pd.read_csv(os.path.join(ROOT, "data", "candidates_literature.csv")).set_index("cand_id")
    out, seen = [], set()
    for m in json.load(open(os.path.join(ROOT, "data", "cadences.json"))):
        if m.get("status") != "OK":
            continue
        f = float(lit.loc[m["cand_id"], "f_pub_mhz"])
        for c in m["cadences"]:
            for s in c["scans"]:
                k = (s["url"], round(f, 1))
                if k not in seen:
                    seen.add(k); out.append((s["url"], s["md5sum"], f, 0.2, m["cand_id"]))
            for s in c["t4_pool"]:
                k = (s["url"], round(f, 1))
                if k not in seen:
                    seen.add(k); out.append((s["url"], s["md5sum"], f, 0.2, m["cand_id"] + "_T4"))
    p2 = os.path.join(ROOT, "results", "phase2", "sample.json")
    if os.path.exists(p2):
        for w in json.load(open(p2)):
            for s in w["scans"]:
                out.append((s["url"], s["md5sum"], w["f_center"], 0.01, w["win_id"]))
    return out


if __name__ == "__main__":
    # usage: prefetch.py K N  -> this worker handles jobs i with i % N == K (independent processes, no pool)
    k, n = int(sys.argv[1]), int(sys.argv[2])
    J = jobs()
    mine = [j for i, j in enumerate(J) if i % n == k]
    print(len(J), "windows total;", len(mine), "for worker", k, flush=True)
    for i, j in enumerate(mine):
        r = job(j)
        if r:
            print("ERR", r, flush=True)
    print("prefetch worker done", k, flush=True)
