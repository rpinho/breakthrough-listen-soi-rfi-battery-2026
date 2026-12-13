"""Track check (FREEZE section 3, secondary detector): de-drift a scan along a straight track and measure
the peak S/N near the expected frequency. Our own code, independent of turboSETI."""
import numpy as np
from scipy.ndimage import median_filter


def dedrift_sum(x, df_hz, dt_s, drift_hz_s, t0_offset_s=0.0):
    """Sum time rows of x (nt, nchan) after shifting each row so that a signal with the given physical drift
    (df/dt in Hz/s) lines up with its position at the scan's mid-time. df_hz is the signed channel width
    (foff in Hz; negative if frequency decreases with channel index)."""
    nt, nc = x.shape
    tmid = (nt - 1) / 2.0
    out = np.zeros(nc)
    for i in range(nt):
        shift_hz = drift_hz_s * (i - tmid) * dt_s
        sh = int(round(shift_hz / df_hz))  # channels the signal moved at row i relative to mid-time
        out += np.roll(x[i], -sh)
    return out


def snr_spectrum(s, smooth=513):
    """Flatten a summed spectrum (running median) and return robust S/N per channel."""
    base = median_filter(s, size=smooth, mode="nearest")
    r = s - base
    med = np.median(r)
    mad = 1.4826 * np.median(np.abs(r - med))
    if mad <= 0:
        mad = np.std(r) or 1.0
    return (r - med) / mad


def track_snr(x, fch1_mhz, foff_mhz, dt_s, f_expect_mhz, drift_hz_s, band_hz, drift_search=None,
              drift_step=None):
    """Peak S/N within +-band_hz of f_expect_mhz (frequency at the scan's mid-time). If drift_search is given
    (max |drift| Hz/s), the drift is searched on a grid of drift_step around drift_hz_s and the best kept.
    Returns dict(snr, f_mhz, drift)."""
    nt, nc = x.shape
    df_hz = foff_mhz * 1e6
    T = nt * dt_s
    if drift_step is None:
        drift_step = abs(df_hz) / T
    drifts = [drift_hz_s]
    if drift_search:
        drifts = np.arange(-drift_search, drift_search + drift_step / 2, drift_step)
    ic = (f_expect_mhz - fch1_mhz) / foff_mhz
    hw = band_hz / abs(df_hz)
    lo = int(max(0, np.floor(ic - hw)))
    hi = int(min(nc - 1, np.ceil(ic + hw)))
    if hi <= lo:
        return dict(snr=np.nan, f_mhz=np.nan, drift=np.nan, in_window=False)
    # work on a sub-window for speed: band plus margin for drift shifts and smoothing
    margin = int(abs(max(np.abs(drifts))) * T / abs(df_hz)) + 1200
    a0 = max(0, lo - margin); a1 = min(nc, hi + margin + 1)
    xs = x[:, a0:a1]
    # Baseline (bandpass) and robust noise are computed once from the zero-drift sum: the bandpass does not
    # depend on the trial drift, and this keeps the drift search linear in the number of trials.
    s0 = xs.sum(0)
    base = median_filter(s0, size=513, mode="nearest")
    r0 = s0 - base
    med = np.median(r0)
    mad = 1.4826 * np.median(np.abs(r0 - med)) or (np.std(r0) or 1.0)
    best = dict(snr=-np.inf, f_mhz=np.nan, drift=np.nan, in_window=True)
    for d in drifts:
        s = (dedrift_sum(xs, df_hz, dt_s, d) - base - med) / mad
        seg = s[lo - a0:hi - a0 + 1]
        j = int(np.argmax(seg))
        if seg[j] > best["snr"]:
            best = dict(snr=float(seg[j]), f_mhz=float(fch1_mhz + (lo + j) * foff_mhz), drift=float(d),
                        in_window=True)
    return best
