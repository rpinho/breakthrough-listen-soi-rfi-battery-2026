"""POST-HOC check (not part of the frozen battery, does not change any verdict).
Price et al. (2020) discuss two HIP 54677 events: they tie a similar signal ~1 kHz lower in an observation of HIP 103388
(MJD 57552.40) to the first (our P20-01), and report interference within 40 Hz of the second (our P20-02).
This script fetches that HIP 103388 cadence at P20-02's coarse channel, runs turboSETI on each scan and lists
narrowband hits within +-5 kHz of 1439.0667 MHz. It also draws waterfalls of both cadences.
Writes results/posthoc_P20-02.json and results/fig_P20-02.png."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import pandas as pd
import blio, turbo, catalog

ROOT = blio.ROOT
F0 = 1439.0667
NCH = 2 ** 20


def cadence(target, mjd, f):
    row = pd.Series(dict(cand_id="posthoc", target=target, telescope="GBT", receiver="L", scan_id=None, mjd_pub=mjd))
    m = catalog.match(row)
    assert m["status"] == "OK", m["status"]
    return m["cadences"][0]["scans"]


def run(target, mjd, tag):
    wdir = os.path.join(blio.WORK, "turbo", tag); os.makedirs(wdir, exist_ok=True)
    out = []
    xs = []
    for s in cadence(target, mjd, F0):
        p = blio.fetch_window(s["url"], F0, half_mhz=0.2, md5=s["md5sum"], tag=tag)
        x, a = blio.read_local(p)
        dat = turbo.find_doppler(p, wdir, max_drift=4.0, snr=10.0, n_coarse=x.shape[1] // NCH)
        h = turbo.read_dat(dat)
        near = h[(h.Freq - F0).abs() * 1e6 <= 5000] if len(h) else h
        out.append(dict(target=s["target"], scan=s["url"].split("/")[-1], mjd=s["mjd"],
                        hits=[dict(f=float(r.Freq), drift=float(r.DriftRate), snr=float(r.SNR)) for _, r in near.iterrows()]))
        i = int(round((F0 - a["fch1"]) / a["foff"])); w = int(2500 / (abs(a["foff"]) * 1e6))
        seg = x[:, i - w:i + w]
        f = a["fch1"] + np.arange(i - w, i + w) * a["foff"]
        xs.append((s["target"], f, seg))
        del x
    return out, xs


def main():
    res = {}
    figs = {}
    for tag, tgt, mjd in (("posthoc_HIP54677", "HIP54677", 57517.101655), ("posthoc_HIP103388", "HIP103388", 57552.399479)):
        res[tgt], figs[tgt] = run(tgt, mjd, tag)
        print(tgt, json.dumps(res[tgt], indent=1), flush=True)
    json.dump(res, open(os.path.join(ROOT, "results", "posthoc_P20-02.json"), "w"), indent=1)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(6, 2, figsize=(9, 10), sharex=True)
    for j, tgt in enumerate(("HIP54677", "HIP103388")):
        for k, (name, f, seg) in enumerate(figs[tgt]):
            v = seg / np.median(seg)
            ax[k, j].imshow(v, aspect="auto", origin="upper", extent=[(f[0] - F0) * 1e6, (f[-1] - F0) * 1e6, seg.shape[0], 0],
                            vmin=np.percentile(v, 5), vmax=np.percentile(v, 99.5), cmap="viridis")
            ax[k, j].set_ylabel(name, fontsize=7)
        ax[0, j].set_title(f"{tgt} cadence (ON, OFF, ON, OFF, ON, OFF)", fontsize=9)
        ax[-1, j].set_xlabel(f"Hz from {F0} MHz")
    fig.suptitle("P20-02 (HIP 54677) and the HIP 103388 cadence Price et al. cite (post-hoc)", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "results", "fig_P20-02.png"), dpi=110)


if __name__ == "__main__" and len(sys.argv) == 1:
    main()


def track_numbers():
    """Track-check S/N (the battery's own statistic) at the P20-02 frequency in every scan of both cadences."""
    import glob, track
    res = json.load(open(os.path.join(ROOT, "results", "posthoc_P20-02.json")))
    for tgt, rows in res.items():
        if not isinstance(rows, list):
            continue
        for r in rows:
            for p in sorted(q for q in glob.glob(os.path.join(blio.WORK, r["scan"].replace(".h5", "") + ".c*.h5")) if "part" not in q):
                x, a = blio.read_local(p)   # the file whose window holds the frequency
                f_hi = a["fch1"]; f_lo = a["fch1"] + x.shape[1] * a["foff"]
                if min(f_lo, f_hi) < 1439.06768 < max(f_lo, f_hi):
                    break
            t = track.track_snr(x, a["fch1"], a["foff"], a["tsamp"], 1439.06768, 0.0, 400.0, drift_search=4.0)
            r["track_snr_400Hz"] = t["snr"]; r["track_f"] = t["f_mhz"]; r["track_drift"] = t["drift"]
            print(tgt, r["target"], round(t["snr"], 1), round(t["f_mhz"], 6), round(t["drift"], 4))
    json.dump(res, open(os.path.join(ROOT, "results", "posthoc_P20-02.json"), "w"), indent=1)


if __name__ == "__main__" and "--track" in sys.argv:
    track_numbers()


def frame_test():
    """For a transmitter at rest in the barycentric frame in ONE fixed direction, the topocentric frequency changes
    between the two dates by f * (v(dir, t2) - v(dir, t1)) / c, v = barycentric correction. Computed for each of
    the two pointing directions (archive coordinates). Compared with the observed offsets of the HIP 103388 line from
    the first HIP 54677 detection. (A5: replaces the earlier two-direction comparison.)"""
    from astropy.coordinates import SkyCoord, EarthLocation
    from astropy.time import Time
    import astropy.units as u
    gbt = EarthLocation(lat=38.4331 * u.deg, lon=-79.8398 * u.deg, height=807 * u.m)
    def v(c, mjd):
        return c.radial_velocity_correction("barycentric", obstime=Time(mjd, format="mjd"), location=gbt).to(u.km / u.s).value
    res = json.load(open(os.path.join(ROOT, "results", "posthoc_P20-02.json")))
    t1 = res["HIP54677"][0]["mjd"]; t2 = res["HIP103388"][0]["mjd"]
    dirs = {}
    for tgt, mjd in (("HIP54677", 57517.101655), ("HIP103388", 57552.399479)):
        s0 = cadence(tgt, mjd, F0)[0]
        c = SkyCoord(s0["ra"] * u.deg, s0["decl"] * u.deg)
        dv = v(c, t2) - v(c, t1)
        dirs[tgt] = dict(ra_deg=s0["ra"], dec_deg=s0["decl"], v_t1_kms=v(c, t1), v_t2_kms=v(c, t2),
                         shift_if_fixed_in_this_direction_hz=dv / 299792.458 * F0 * 1e6)
    f1 = res["HIP54677"][0]["track_f"]
    obs = [(r["track_f"] - f1) * 1e6 for r in res["HIP103388"]]
    res["frame_test"] = dict(directions=dirs, observed_offsets_hz=obs,
                             note="offsets of the HIP 103388 line (track peak per scan) from the first HIP 54677 track peak")
    json.dump(res, open(os.path.join(ROOT, "results", "posthoc_P20-02.json"), "w"), indent=1)
    print(json.dumps(res["frame_test"], indent=1))


if __name__ == "__main__" and "--frame" in sys.argv:
    frame_test()
