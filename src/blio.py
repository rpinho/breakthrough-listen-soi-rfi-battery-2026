"""Read frequency windows of Breakthrough Listen fine-resolution HDF5 files by HTTP range requests,
and write them as small blimpy/turboSETI-readable filterbank HDF5 files.

GBT .0000.h5 products are chunked (1, 1, 1048576): one chunk = one 2.9296875 MHz coarse channel and one
time sample, so a window of whole chunks is a whole number of coarse channels.
"""
import csv, hashlib, json, os, time, warnings
import numpy as np
import h5py, hdf5plugin  # noqa: F401  (registers bitshuffle)
import fsspec

warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.environ.get("SETI1213_WORK", os.path.join(ROOT, "_work"))
FETCH_LOG = os.path.join(ROOT, "data", "fetch_log.csv")
HDR_KEYS = ["az_start", "data_type", "fch1", "foff", "machine_id", "nbits", "nchans", "nifs", "source_name",
            "src_dej", "src_raj", "telescope_id", "tsamp", "tstart", "za_start"]


def _attrs(d):
    out = {}
    for k, v in d.attrs.items():
        if isinstance(v, bytes):
            v = v.decode()
        if isinstance(v, np.generic):
            v = v.item()
        if isinstance(v, np.ndarray):
            continue
        out[k] = v
    return out


def _fs():
    import aiohttp
    return fsspec.filesystem("https", client_kwargs={"timeout": aiohttp.ClientTimeout(total=900, sock_read=90)})


def open_remote(url):
    fs = _fs()
    f = fs.open(url, "rb", block_size=4 * 2 ** 20, cache_type="blockcache")
    return h5py.File(f, "r")


def header(url):
    with open_remote(url) as h:
        d = h["data"]
        a = _attrs(d)
        a["shape"] = list(d.shape)
        a["chunks"] = list(d.chunks) if d.chunks else None
        return a


def chunk_range_for(a, f_lo, f_hi):
    """Chunk indices (along frequency) covering [f_lo, f_hi] MHz."""
    nch = a["chunks"][2] if a.get("chunks") else 2 ** 20
    fch1, foff = a["fch1"], a["foff"]
    i1 = (f_lo - fch1) / foff
    i2 = (f_hi - fch1) / foff
    lo, hi = sorted([i1, i2])
    c0 = int(np.floor(lo / nch))
    c1 = int(np.floor(hi / nch))
    nmax = a["shape"][2] // nch - 1
    return max(0, c0), min(nmax, c1), nch


def fetch_window(url, f_mhz, half_mhz=0.2, out_path=None, md5=None, tag=""):
    """Fetch whole chunks covering f_mhz +- half_mhz. Returns local path (cached). Uses the raw-chunk fast path
    (byte-identical output, checked) and falls back to plain h5py-over-HTTP reads if it fails."""
    try:
        return fetch_window_fast(url, f_mhz, half_mhz=half_mhz, out_path=out_path, md5=md5, tag=tag)
    except Exception:
        pass
    return fetch_window_slow(url, f_mhz, half_mhz=half_mhz, out_path=out_path, md5=md5, tag=tag)


def fetch_window_slow(url, f_mhz, half_mhz=0.2, out_path=None, md5=None, tag=""):
    os.makedirs(WORK, exist_ok=True)
    a = header(url)
    c0, c1, nch = chunk_range_for(a, f_mhz - half_mhz, f_mhz + half_mhz)
    if out_path is None:
        base = os.path.basename(url).replace(".h5", "")
        out_path = os.path.join(WORK, f"{base}.c{c0}-{c1}.h5")
    if os.path.exists(out_path):
        return out_path
    t = time.time()
    with open_remote(url) as h:
        d = h["data"]
        x = d[:, :, c0 * nch:(c1 + 1) * nch].astype(np.float32)
    hdr = {k: a[k] for k in HDR_KEYS if k in a}
    hdr["fch1"] = a["fch1"] + c0 * nch * a["foff"]
    hdr["nchans"] = x.shape[2]
    write_h5(out_path, x, hdr)
    new = not os.path.exists(FETCH_LOG)
    with open(FETCH_LOG, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["utc", "tag", "url", "archive_md5", "chunk_lo", "chunk_hi", "chan_lo", "chan_hi",
                        "f_lo_mhz", "f_hi_mhz", "seconds"])
        f_a = hdr["fch1"]; f_b = hdr["fch1"] + (x.shape[2] - 1) * a["foff"]
        w.writerow([time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), tag, url, md5 or "", c0, c1,
                    c0 * nch, (c1 + 1) * nch - 1, min(f_a, f_b), max(f_a, f_b), round(time.time() - t, 1)])
    return out_path


def read_local(path):
    with h5py.File(path, "r") as h:
        d = h["data"]
        x = d[:, 0, :].astype(np.float32)
        a = _attrs(d)
    return x, a


def freqs(a, n=None):
    n = n or a["nchans"]
    return a["fch1"] + np.arange(n) * a["foff"]


def write_h5(out_path, x, hdr):
    """x: (nt, 1, nchan) or (nt, nchan) float32; hdr: filterbank header dict."""
    if x.ndim == 2:
        x = x[:, None, :]
    x = x.astype(np.float32)
    hdr = dict(hdr); hdr["nchans"] = x.shape[2]
    tmp = out_path + ".part"
    with h5py.File(tmp, "w") as o:
        o.attrs["CLASS"] = "FILTERBANK"
        o.attrs["VERSION"] = "1.0"
        ds = o.create_dataset("data", data=x, chunks=(1, 1, x.shape[2]), **hdf5plugin.Bitshuffle())
        ds.attrs["DIMENSION_LABELS"] = np.array(["frequency", "feed_id", "time"], dtype=object)
        for k, v in hdr.items():
            if k in HDR_KEYS:
                ds.attrs[k] = v
        m = o.create_dataset("mask", data=np.zeros(x.shape, dtype=np.uint8), chunks=(1, 1, x.shape[2]),
                             **hdf5plugin.Bitshuffle())
        m.attrs["DIMENSION_LABELS"] = np.array(["frequency", "feed_id", "time"], dtype=object)
    os.replace(tmp, out_path)
    return out_path


# ---------------- SIGPROC filterbank (.fil) over HTTP: one range request per spectrum row -------------
import struct
from concurrent.futures import ThreadPoolExecutor
import requests as _rq

_INT = {"telescope_id", "machine_id", "data_type", "nchans", "nbits", "nifs", "nbeams", "ibeam", "barycentric",
        "pulsarcentric"}
_DBL = {"tstart", "tsamp", "fch1", "foff", "src_raj", "src_dej", "az_start", "za_start", "refdm"}


def fil_header(url):
    b = _rq.get(url, headers={"Range": "bytes=0-4095"}, timeout=60).content
    i = 0
    def rs():
        nonlocal i
        n = struct.unpack("<i", b[i:i + 4])[0]; i += 4
        s = b[i:i + n].decode(); i += n
        return s
    assert rs() == "HEADER_START"
    h = {}
    while True:
        k = rs()
        if k == "HEADER_END":
            break
        if k in _INT:
            h[k] = struct.unpack("<i", b[i:i + 4])[0]; i += 4
        elif k in _DBL:
            h[k] = struct.unpack("<d", b[i:i + 8])[0]; i += 8
        else:
            h[k] = rs()
    h["hdr_len"] = i
    return h


def fetch_fil_window(url, f_mhz, half_mhz=0.2, out_path=None, md5=None, tag="", size=None):
    os.makedirs(WORK, exist_ok=True)
    h = fil_header(url)
    nch, nifs, nb = h["nchans"], h.get("nifs", 1), h["nbits"]
    assert nb == 32 and nifs == 1, (nb, nifs)
    i1 = int(np.floor((f_mhz - half_mhz - h["fch1"]) / h["foff"]))
    i2 = int(np.floor((f_mhz + half_mhz - h["fch1"]) / h["foff"]))
    c0, c1 = max(0, min(i1, i2)), min(nch - 1, max(i1, i2))
    if out_path is None:
        out_path = os.path.join(WORK, os.path.basename(url).replace(".fil", f".ch{c0}-{c1}.h5"))
    if os.path.exists(out_path):
        return out_path
    row = nch * 4
    if size is None:
        size = int(_rq.head(url, timeout=60).headers["Content-Length"])
    nt = (size - h["hdr_len"]) // row
    t = time.time()
    def get(k):
        a = h["hdr_len"] + k * row + c0 * 4
        bb = a + (c1 - c0 + 1) * 4 - 1
        for att in range(5):
            try:
                r = _rq.get(url, headers={"Range": f"bytes={a}-{bb}"}, timeout=120)
                if len(r.content) == bb - a + 1:
                    return np.frombuffer(r.content, dtype="<f4")
            except Exception:
                pass
            time.sleep(2 * (att + 1))
        raise RuntimeError(f"range read failed {url} row {k}")
    with ThreadPoolExecutor(8) as ex:
        rows = list(ex.map(get, range(nt)))
    x = np.stack(rows)[:, None, :]
    hdr = {k: h[k] for k in HDR_KEYS if k in h}
    hdr["fch1"] = h["fch1"] + c0 * h["foff"]
    hdr["nchans"] = x.shape[2]
    hdr.setdefault("source_name", h.get("source_name", ""))
    write_h5(out_path, x, hdr)
    new = not os.path.exists(FETCH_LOG)
    with open(FETCH_LOG, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["utc", "tag", "url", "archive_md5", "chunk_lo", "chunk_hi", "chan_lo", "chan_hi",
                        "f_lo_mhz", "f_hi_mhz", "seconds"])
        fa = hdr["fch1"]; fb = hdr["fch1"] + (x.shape[2] - 1) * h["foff"]
        w.writerow([time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), tag, url, md5 or "", "", "", c0, c1,
                    min(fa, fb), max(fa, fb), round(time.time() - t, 1)])
    return out_path


# ---------------- fast path: raw chunk range requests + local HDF5 decode -------------------------------
def fetch_window_fast(url, f_mhz, half_mhz=0.2, out_path=None, md5=None, tag="", threads=4):
    """Same output as fetch_window, but each compressed chunk is fetched with one HTTP range request and decoded
    by writing it into a local dataset with the source's filter pipeline (h5py write_direct_chunk).
    The window is always whole coarse channels (2^20 fine channels). Files chunked differently (e.g. rawspec
    products with 78,848-channel chunks) get every overlapping chunk, then are trimmed to the coarse channels."""
    os.makedirs(WORK, exist_ok=True)
    t = time.time()
    CC = 2 ** 20
    fs = _fs()
    with h5py.File(fs.open(url, "rb", block_size=2 ** 16, cache_type="blockcache"), "r") as h:  # small blocks: index nodes are tiny
        d = h["data"]
        a = _attrs(d); a["shape"] = list(d.shape); a["chunks"] = list(d.chunks)
        cw = a["chunks"][2]
        a_cc = dict(a); a_cc["chunks"] = [1, 1, CC]
        c0, c1, _ = chunk_range_for(a_cc, f_mhz - half_mhz, f_mhz + half_mhz)   # coarse channels
        if out_path is None:
            out_path = os.path.join(WORK, f"{os.path.basename(url).replace('.h5', '')}.c{c0}-{c1}.h5")
        if os.path.exists(out_path):
            return out_path
        lo, hi = c0 * CC, (c1 + 1) * CC
        k0, k1 = lo // cw, (hi - 1) // cw
        pl = d.id.get_create_plist()
        filters = [pl.get_filter(i) for i in range(pl.get_nfilters())]
        nt = d.shape[0]
        infos = {}
        for ti in range(nt):
            for k in range(k0, k1 + 1):
                ci = d.id.get_chunk_info_by_coord((ti, 0, k * cw))
                infos[(ti, k)] = (ci.byte_offset, ci.size, ci.filter_mask)
    def get(item):
        (ti, k), (off, size, fm) = item
        for att in range(5):
            try:
                r = _rq.get(url, headers={"Range": f"bytes={off}-{off + size - 1}"}, timeout=180)
                if len(r.content) == size:
                    return (ti, k, r.content, fm)
            except Exception:
                pass
            time.sleep(2 * (att + 1))
        raise RuntimeError(f"chunk read failed {url} {ti} {k}")
    with ThreadPoolExecutor(threads) as ex:
        raw = list(ex.map(get, infos.items()))
    tmp = out_path + ".raw.part"
    width = (k1 - k0 + 1) * cw
    with h5py.File(tmp, "w") as o:
        kw = {}
        if filters:
            fid, flags, cd, name = filters[0]
            kw = dict(compression=fid, compression_opts=tuple(cd[3:]))  # user-level (block size, lz4)
        ds = o.create_dataset("data", shape=(nt, 1, width), dtype="<f4", chunks=(1, 1, cw), **kw)
        for ti, k, b, fm in raw:
            ds.id.write_direct_chunk((ti, 0, (k - k0) * cw), b, fm)
    with h5py.File(tmp, "r") as o:
        x = o["data"][:, :, lo - k0 * cw: hi - k0 * cw]
    os.remove(tmp)
    hdr = {k: a[k] for k in HDR_KEYS if k in a}
    hdr["fch1"] = a["fch1"] + lo * a["foff"]
    write_h5(out_path, x, hdr)
    new = not os.path.exists(FETCH_LOG)
    with open(FETCH_LOG, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["utc", "tag", "url", "archive_md5", "chunk_lo", "chunk_hi", "chan_lo", "chan_hi",
                        "f_lo_mhz", "f_hi_mhz", "seconds"])
        fa = hdr["fch1"]; fb = hdr["fch1"] + (x.shape[2] - 1) * a["foff"]
        w.writerow([time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), tag + "|fast", url, md5 or "", c0, c1,
                    lo, hi - 1, min(fa, fb), max(fa, fb), round(time.time() - t, 1)])
    return out_path
