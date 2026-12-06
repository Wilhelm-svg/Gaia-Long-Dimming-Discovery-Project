"""Infrared verification: AllWISE (2010) W1-W4 photometry and the NEOWISE-R single-exposure
light curve (2014-2024) from IRSA TAP. IR excess (W1-W2, W3) or IR brightening around an
optical dip points to dust or debris (ASASSN-21qj, Gaia-GIC-1). Cached via tap.query.
"""
from tap import query

IRSA = "https://irsa.ipac.caltech.edu/TAP"
R = 3.0 / 3600


def allwise(sid, ra, dec):
    q = (f"SELECT TOP 1 designation, w1mpro, w2mpro, w3mpro, w4mpro, w1sigmpro, w2sigmpro, w3snr, w4snr "
         f"FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {R})) = 1")
    d = query(q, name=f"allwise_{sid}", service=IRSA, retries=2, timeout=180)
    return d.iloc[0].to_dict() if len(d) else {}


def neowise(sid, ra, dec):
    q = (f"SELECT mjd, w1mpro, w1sigmpro, w2mpro, w2sigmpro, qual_frame FROM neowiser_p1bs_psd "
         f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {R})) = 1")
    return query(q, name=f"neowise_{sid}", service=IRSA, retries=2, timeout=300)
