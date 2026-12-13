"""Calibrate turboSETI's reported drift sign against planted signals of known physical sign (A1.2)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import blio, inject, track, turbo

URL = ("https://bldata.berkeley.edu/pipeline/AGBT16B_999_33/holding/"
       "spliced_blc0001020304050607_guppi_57661_33091_HIP13402_0011.gpuspec.0000.h5")  # access-test file
p = blio.fetch_window(URL, 2050.3, half_mhz=0.01, tag="sign_calibration")
x, a = blio.read_local(p)
f = blio.freqs(a)
out = []
for k, (drift, df_off) in enumerate([(+0.5, -0.6), (-0.5, -0.3), (+2.0, 0.3), (-2.0, 0.6), (+0.1, 0.9)]):
    fmid = a["fch1"] + a["foff"] * x.shape[1] / 2 + df_off  # MHz
    y = inject.plant(x, a, fmid, drift, 40)
    q = os.path.join(blio.WORK, f"signcal_{k}.h5")
    blio.write_h5(q, y, a)
    dat = turbo.find_doppler(q, os.path.join(blio.WORK, "signcal_dat"), max_drift=4.0, snr=10, n_coarse=1)
    hits = turbo.read_dat(dat)
    near = hits[(hits.Freq - fmid).abs() < 0.002] if len(hits) else hits
    tr = track.track_snr(x=y, fch1_mhz=a["fch1"], foff_mhz=a["foff"], dt_s=a["tsamp"], f_expect_mhz=fmid,
                         drift_hz_s=0, band_hz=200, drift_search=4.0)
    rec = dict(planted_drift=drift, planted_f=fmid,
               turbo_drift=[float(v) for v in near.DriftRate] if len(near) else [],
               turbo_snr=[float(v) for v in near.SNR] if len(near) else [],
               turbo_freq=[float(v) for v in near.Freq] if len(near) else [],
               track_drift=tr["drift"], track_snr=tr["snr"], track_f=tr["f_mhz"])
    print(rec); out.append(rec)
json.dump(dict(file=URL, foff_mhz=a["foff"], rows=out), open(os.path.join(blio.ROOT, "results", "sign_calibration.json"), "w"), indent=1)
