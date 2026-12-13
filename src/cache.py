"""Pick the cached local window of a scan that actually contains a frequency (several windows of one scan can
be cached, e.g. P20-01 and P20-02 lie 3 MHz apart in the same HIP 54677 scans). Raises if none does."""
import glob, os
import h5py
import blio


def window_for(scan_name, f_mhz):
    base = scan_name.replace(".h5", "").replace(".fil", "")
    for p in sorted(glob.glob(os.path.join(blio.WORK, base + ".c*.h5")) + glob.glob(os.path.join(blio.WORK, base + ".ch*.h5"))):
        if ".part" in p:
            continue
        with h5py.File(p, "r") as h:
            a = dict(h["data"].attrs); n = h["data"].shape[-1]
        f1 = a["fch1"]; f2 = a["fch1"] + (n - 1) * a["foff"]
        if min(f1, f2) <= f_mhz <= max(f1, f2):
            return p
    raise FileNotFoundError(f"no cached window of {scan_name} contains {f_mhz}")


def dat_for(window_path, cid):
    d = os.path.join(blio.WORK, "turbo", cid, os.path.basename(window_path).replace(".h5", ".dat"))
    if not os.path.exists(d):
        raise FileNotFoundError(d)
    return d
