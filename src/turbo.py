"""turboSETI wrapper: FindDoppler per scan, find_event_pipeline per cadence (BL defaults)."""
import contextlib, glob, io, os, warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")


def find_doppler(h5, out_dir, max_drift, snr=10.0, n_coarse=None):
    from turbo_seti.find_doppler.find_doppler import FindDoppler
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.splitext(os.path.basename(h5))[0]
    dat = os.path.join(out_dir, base + ".dat")
    if os.path.exists(dat):
        return dat
    kw = dict(max_drift=max_drift, snr=snr, out_dir=out_dir, log_level_int=40)
    if n_coarse:
        kw["n_coarse_chan"] = n_coarse
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        FindDoppler(h5, **kw).search()
    return dat


def read_dat(dat):
    from turbo_seti.find_event.find_event import read_dat as rd
    with contextlib.redirect_stdout(io.StringIO()):
        return rd(dat)


def events(h5_list, dat_list, out_dir, filter_threshold=3, tag="cad"):
    """Run find_event_pipeline over a 6-scan cadence (ON first). Returns DataFrame (possibly empty)."""
    from turbo_seti.find_event.find_event_pipeline import find_event_pipeline
    os.makedirs(out_dir, exist_ok=True)
    dl = os.path.join(out_dir, f"{tag}_dats.lst"); hl = os.path.join(out_dir, f"{tag}_h5s.lst")
    open(dl, "w").write("\n".join(dat_list) + "\n")
    open(hl, "w").write("\n".join(h5_list) + "\n")
    csv = os.path.join(out_dir, f"{tag}_f{filter_threshold}.csv")
    if os.path.exists(csv):
        os.remove(csv)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        df = find_event_pipeline(dl, h5_file_list_str=hl, filter_threshold=filter_threshold, number_in_cadence=6,
                                 on_source_complex_cadence=False, csv_name=csv, saving=True,
                                 user_validation=False, sortby_tstart=True)
    if df is None:
        return pd.DataFrame()
    return df
