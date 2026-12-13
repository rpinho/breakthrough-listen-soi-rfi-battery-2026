"""Drift a barycentric-stationary transmitter would show at a telescope (T2/T5).

astropy's radial_velocity_correction(kind='barycentric') is the velocity v_c to ADD to a measured topocentric
radial velocity to get the barycentric one. For a source at rest relative to the barycentre the topocentric
radial velocity is -v_c, so the received frequency is f0 (1 + v_c / c) and the drift is f0 * dv_c/dt / c.
"""
import numpy as np
import astropy.units as u
from astropy.coordinates import SkyCoord, EarthLocation
from astropy.time import Time
from astropy.constants import c

SITES = {
    "GBT": EarthLocation.from_geodetic(lon=-79.839835 * u.deg, lat=38.433121 * u.deg, height=807.43 * u.m),
    "Parkes": EarthLocation.from_geodetic(lon=148.263510 * u.deg, lat=-32.998370 * u.deg, height=414.80 * u.m),
    "MeerKAT": EarthLocation.from_geodetic(lon=21.443888 * u.deg, lat=-30.710555 * u.deg, height=1086.6 * u.m),
    "VLA": EarthLocation.from_geodetic(lon=-107.6184 * u.deg, lat=34.0784 * u.deg, height=2124 * u.m),
}


def vcorr(ra_deg, dec_deg, mjd, site):
    sc = SkyCoord(ra=ra_deg * u.deg, dec=dec_deg * u.deg)
    t = Time(mjd, format="mjd", scale="utc")
    return sc.radial_velocity_correction(kind="barycentric", obstime=t, location=SITES[site]).to(u.m / u.s).value


def earth_drift_hz_s(ra_deg, dec_deg, mjd, site, f_mhz, dt_s=60.0):
    """Expected drift (Hz/s) for a barycentric-stationary transmitter at f_mhz."""
    d = dt_s / 86400.0
    v1 = vcorr(ra_deg, dec_deg, mjd - d, site)
    v2 = vcorr(ra_deg, dec_deg, mjd + d, site)
    a = (v2 - v1) / (2 * dt_s)
    return f_mhz * 1e6 * a / c.value


if __name__ == "__main__":
    # sanity: Earth rotation alone gives |a| up to ~0.034 m/s^2 -> ~0.16 Hz/s at 1.4 GHz
    for mjd in np.linspace(58000, 58001, 5):
        print(mjd, earth_drift_hz_s(43.135, -11.9, mjd, "GBT", 1400.0))
