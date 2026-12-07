"""One place for Gaia time conversions (2026-12-08). Gaia epoch times (obs_time_rv, g_obs_time, ...) are
days since J2010.0 = JD 2455197.5 = MJD 55197.0 (TCB, barycentric).

NSS t_periastron is days since the release's reference epoch: J2016.0 (MJD 57388.5) in DR3, **J2017.5
(JD 2457936.875, MJD 57936.375) in DR4**. Found empirically in #61: scanning the reference epoch, the
astrometric orbits of 53 binaries reproduce their RV curves (|r| > 0.9 for 51/53) only at 2739.5 d after
J2010.0, i.e. J2017.5; with J2016.0 only 7/53 do. #55 used J2016.0, which is why its periastron comparison
failed even for controls.

Why this module exists: #58 and #60 converted MJD with "MJD - 54797", 400 days wrong, and reported a
DESI/LAMOST mismatch that was our bug. External epochs (DESI, LAMOST, APOGEE) are MJD.
"""
J2010_MJD = 55197.0
J2016_MJD = 57388.5
J2017_5_MJD = 57936.375
DR4_TP_OFFSET = J2017_5_MJD - J2010_MJD  # 2739.375: DR4 t_periastron -> Gaia epoch time


def mjd_to_gaia(mjd):
    """MJD (UTC/TDB; < 0.01 d difference, negligible here) -> Gaia epoch time (days since J2010.0)."""
    return mjd - J2010_MJD


def gaia_to_mjd(t):
    return t + J2010_MJD


def dr4_tperi_to_gaia(t_periastron):
    """DR4 NSS t_periastron (days from J2017.5) -> Gaia epoch time (days from J2010.0)."""
    return t_periastron + DR4_TP_OFFSET
