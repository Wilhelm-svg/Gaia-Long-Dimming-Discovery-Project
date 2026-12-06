"""Infrared verification: AllWISE (2010) W1-W4 photometry and the NEOWISE-R single-exposure
light curve (2014-2024) from IRSA TAP. IR excess (W1-W2, W3) or IR brightening around an
optical dip points to dust or debris (ASASSN-21qj, Gaia-GIC-1). Cached via tap.query.

Trial #40: NEOWISE detections carry their own ra/dec and only the detection nearest the target is
kept per exposure. Without this, a second source within 3" (NEOWISE PSF ~6") was mixed into the
light curve (Gaia23btd: W1 alternating 11.1 / 15.1). Cache name neowise2_<sid> (the old neowise_<sid>
files have no positions and are no longer read).
"""
import numpy as np

from tap import query

IRSA = "https://irsa.ipac.caltech.edu/TAP"
R = 3.0 / 3600
NEO_COLS = "ra, dec, mjd, w1mpro, w1sigmpro, w2mpro, w2sigmpro, qual_frame"


def allwise(sid, ra, dec):
    q = (f"SELECT TOP 1 designation, w1mpro, w2mpro, w3mpro, w4mpro, w1sigmpro, w2sigmpro, w3snr, w4snr "
         f"FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {R})) = 1")
    d = query(q, name=f"allwise_{sid}", service=IRSA, retries=2, timeout=180)
    return d.iloc[0].to_dict() if len(d) else {}


def nearest(d, ra, dec):
    """Per exposure keep the detection nearest (ra, dec); adds sep (arcsec) and n_in_r (detections of
    that exposure within R). Exposures are identified by mjd to 1e-6 d (0.09 s)."""
    if len(d) == 0:
        return d
    d = d.copy()
    d["sep"] = np.hypot((d.ra - ra) * np.cos(np.radians(dec)), d.dec - dec) * 3600
    key = (d.mjd * 1e6).round()
    d["n_in_r"] = key.map(key.value_counts())
    return d.loc[d.groupby(key).sep.idxmin()].sort_values("mjd").reset_index(drop=True)


def blended(d, frac=0.10):
    """True when > frac of exposures had >= 2 detections within R (trial #40 flag)."""
    return bool(len(d) and (d.n_in_r >= 2).mean() > frac)


def neowise(sid, ra, dec):
    q = (f"SELECT {NEO_COLS} FROM neowiser_p1bs_psd "
         f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {R})) = 1")
    return nearest(query(q, name=f"neowise2_{sid}", service=IRSA, retries=2, timeout=300), ra, dec)
