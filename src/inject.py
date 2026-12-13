"""Plant narrowband signals with setigen into real data windows (T6, Phase 2)."""
import numpy as np
import astropy.units as u
import setigen as stg
from scipy.ndimage import median_filter


def local_sigma(x, i_center, half=2000):
    """Per-row noise of a single time row near channel i_center, bandpass removed (robust)."""
    nt, nc = x.shape
    a = max(0, i_center - half); b = min(nc, i_center + half)
    seg = x[:, a:b]
    base = median_filter(seg.mean(0), size=257, mode="nearest")
    r = seg - base[None, :]
    med = np.median(r)
    return 1.4826 * np.median(np.abs(r - med))


def plant(x, a, f_mid_mhz, drift_hz_s, snr, t_ref_mjd=None, width_factor=1.5, half=4000, inplace=False):
    """Plant a signal whose frequency is f_mid_mhz at time t_ref_mjd (default: this scan's mid-time) and that
    drifts at drift_hz_s (physical df/dt). S/N follows setigen's definition (level = snr * sigma / sqrt(nt))
    with sigma measured locally (bandpass removed). Only a +-half-channel slice around the signal is handed to
    setigen (a 4 Hz/s signal moves ~430 channels in 300 s), the rest of the array is untouched.
    Returns a new array."""
    nt, nc = x.shape
    foff_hz = a["foff"] * 1e6; dt = a["tsamp"]
    t0 = a["tstart"]
    if t_ref_mjd is None:
        t_ref_mjd = t0 + (nt * dt / 2) / 86400.0
    f_start_mhz = f_mid_mhz - drift_hz_s * (t_ref_mjd - t0) * 86400.0 / 1e6  # frequency at frame start
    i_c = int(round((f_mid_mhz - a["fch1"]) / a["foff"]))
    sigma = local_sigma(x, min(max(i_c, 0), nc - 1))
    level = snr * sigma / np.sqrt(nt)
    lo = max(0, i_c - half); hi = min(nc, i_c + half)
    sub = x[:, lo:hi]
    fch1_sub = a["fch1"] + lo * a["foff"]
    n = hi - lo
    # Build an ascending-frequency frame (setigen indexes data in ascending order), plant, flip back.
    desc = foff_hz < 0
    xa = (sub[:, ::-1] if desc else sub).astype(np.float64)
    f_lo = fch1_sub + (n - 1) * a["foff"] if desc else fch1_sub
    fr = stg.Frame.from_data(df=abs(foff_hz) * u.Hz, dt=dt * u.s, fch1=f_lo * u.MHz, ascending=True, data=xa)
    fr.add_constant_signal(f_start=f_start_mhz * u.MHz, drift_rate=drift_hz_s * u.Hz / u.s, level=level,
                           width=width_factor * abs(foff_hz) * u.Hz, f_profile_type="sinc2")
    y = fr.get_data()
    out = x if inplace else x.copy()
    out[:, lo:hi] = y[:, ::-1] if desc else y
    return out
