"""Novelty check: is a candidate already catalogued?

- SIMBAD (Harvard mirror; the CDS host times out from here): nearest object within 3",
  main_id, otype, number of references (nbref).
- AAVSO VSX JSON API: nearest variable within 3", name and variability type.
Validated on Gaia17bpp (scratch/test_novelty.py): SIMBAD returns it as a plain '*' with
4 refs while VSX knows it as 'Gaia17bpp' (EA:), so a bland SIMBAD entry is NOT proof of
novelty; both sources are needed, plus a literature (ADS) check for survivors.
DR4 positions are epoch J2017.5; 3" absorbs proper motion for all but nearby stars.
Responses are cached in data/cache/novelty/<source_id>.json.
"""
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from tap import CACHE

# CDS Strasbourg has been offline since late October 2026 (cybersecurity incident; CDS SIMBAD page).
# Official mirrors, fastest first: IDIA (South Africa; 0.8 s on 2026-12-07 with HV And as positive
# control), then Harvard CfA (timed out the same day).
SIMBAD_MIRRORS = ["https://simbad.idia.ac.za/simbad/sim-tap/sync",
                  "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync",  # official CDS mirror name
                  "https://simbad.harvard.edu/simbad/sim-tap/sync",
                  "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]  # last: returns when CDS is back
SIMBAD_TAP = SIMBAD_MIRRORS[0]
VSX_API = "https://vsx.aavso.org/index.php"
RADIUS_DEG = 3.0 / 3600
NCACHE = CACHE / "novelty"


def simbad_tap(adql, timeout=30):
    """Run ADQL on the first SIMBAD mirror that answers; returns list of dicts."""
    errors = []
    for url in SIMBAD_MIRRORS:
        try:
            r = requests.post(url, timeout=timeout, data={"REQUEST": "doQuery", "LANG": "ADQL",
                                                          "FORMAT": "json", "QUERY": adql})
        except Exception as e:  # mirror down or slow: try the next one
            errors.append(f"{url}: {str(e)[:100]}")
            continue
        if r.status_code == 400:  # the query itself is wrong: another mirror will say the same
            raise ValueError(f"SIMBAD rejected the query: {r.text[-600:]}")
        if r.status_code != 200:
            errors.append(f"{url}: HTTP {r.status_code}")
            continue
        js = r.json()
        names = [c["name"] for c in js["metadata"]]
        return [dict(zip(names, row)) for row in js.get("data", [])]
    raise RuntimeError("all SIMBAD mirrors failed: " + " | ".join(errors))


def _simbad(ra, dec):
    rows = simbad_tap(f"SELECT TOP 1 oid, main_id, otype, nbref, DISTANCE(POINT('ICRS', ra, dec), "
                      f"POINT('ICRS', {ra}, {dec}))*3600 AS sep FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), "
                      f"CIRCLE('ICRS', {ra}, {dec}, {RADIUS_DEG})) = 1 ORDER BY sep")
    return rows[0] if rows else {}


def simbad_cone(ra, dec, radius_arcsec=10.0):
    """All SIMBAD objects within radius, nearest first, with type, reference count and identifiers."""
    return simbad_tap(f"SELECT b.oid, b.main_id, b.otype, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), "
                      f"POINT('ICRS', {ra}, {dec}))*3600 AS sep, i.ids FROM basic AS b "
                      f"LEFT OUTER JOIN ids AS i ON i.oidref = b.oid "
                      f"WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', {ra}, {dec}, {radius_arcsec / 3600})) = 1 "
                      f"ORDER BY sep")


def simbad_refs(oid):
    """Papers SIMBAD links to an object (bibcode, year, title): a partial substitute for ADS."""
    # "year" is an ADQL reserved word and must be quoted (server hint, 2026-12-07)
    # and ORDER BY needs an unqualified alias here
    rows = simbad_tap(f'SELECT r.bibcode, r."year" AS yr, r.title FROM has_ref AS h JOIN ref AS r ON r.oidbib = h.oidbibref '
                      f'WHERE h.oidref = {int(oid)} ORDER BY yr')
    return [{**r, "year": r.pop("yr")} for r in rows]


def _vsx(ra, dec):
    # 5" for VSX: positions of older variables (GCVS-era) can be off by several arcsec.
    r = requests.get(VSX_API, timeout=60, params={"view": "api.list", "ra": ra, "dec": dec,
                                                  "radius": 5.0 / 3600, "format": "json"})
    r.raise_for_status()
    objs = (r.json().get("VSXObjects") or {}).get("VSXObject") or []
    return objs[0] if objs else {}


SESAME = "https://vizier.cfa.harvard.edu/viz-bin/nph-sesame/-oI/S"


def sesame(dr3_source_id):
    """SIMBAD lookup by name through Sesame (Harvard mirror) when SIMBAD TAP/web are down.
    SIMBAD stores Gaia DR3 ids as identifiers, so 'Gaia DR3 <id>' resolves any SIMBAD object
    already cross-matched to Gaia. Validated 2026-12-06: lead 423817344029845632 -> V* with
    ids [LPP2021] V55 (Lata+2021). A miss means 'no SIMBAD entry carrying this Gaia id', which
    is weaker than a cone search (objects not cross-matched to Gaia are missed)."""
    r = requests.get(f"{SESAME}?Gaia%20DR3%20{int(dr3_source_id)}", timeout=60)
    r.raise_for_status()
    t = r.text
    if "%@" not in t:
        return {}
    otype = next((l[5:].strip() for l in t.splitlines() if l.startswith("%C.0")), None)
    ids = [l.split(" ", 1)[1].strip() for l in t.splitlines() if l.startswith("%I") and " " in l]
    nb = next((l[3:].strip() for l in t.splitlines() if l.startswith("#B")), None)
    return {"otype": otype, "ids": ids, "nbref": int(nb) if nb and nb.isdigit() else None}


def to_j2000(ra, dec, pmra, pmdec):
    """Move a Gaia DR4 (epoch 2017.5) position back to epoch 2000 using proper motion (mas/yr).
    Catalogue positions are mostly ~J2000 epoch; without this, stars with pm > ~170 mas/yr
    fall outside the 3" match radius and would be wrongly flagged as 'new' (review point 4f)."""
    if not (np.isfinite(pmra) and np.isfinite(pmdec)):
        return ra, dec
    dt = -17.5
    return (ra + pmra * dt / 3.6e6 / max(np.cos(np.radians(dec)), 1e-6), dec + pmdec * dt / 3.6e6)


def lookup(sid, ra, dec):
    NCACHE.mkdir(parents=True, exist_ok=True)
    f = NCACHE / f"{sid}.json"
    if f.exists():
        return json.loads(f.read_text())
    out = {}
    global _simbad_down
    for key, fn in (("simbad", _simbad), ("vsx", _vsx)):
        if key == "simbad" and _simbad_down >= 3:  # service down: stop hammering it, record unchecked
            out["simbad_err"] = "skipped: SIMBAD unreachable this run"
            continue
        for attempt in range(2):
            try:
                out[key] = fn(ra, dec)
                if key == "simbad":
                    _simbad_down = 0
                break
            except Exception as e:
                out[key + "_err"] = str(e)[:100]
                if key == "simbad":
                    _simbad_down += 1
                time.sleep(3)
        time.sleep(0.5)  # be polite to public services
    if "simbad" in out and "vsx" in out:  # cache only complete answers
        f.write_text(json.dumps(out))
    return out


_simbad_down = 0


def gaia_context(source_ids, tag):
    """Gaia alert names (gaiadr4.science_alerts) and DR3 ids (gaiadr4.dr3_neighbourhood)."""
    from tap import query
    ids = ",".join(str(int(s)) for s in source_ids)
    a = query(f"SELECT source_id, name AS alert_name FROM gaiadr4.science_alerts WHERE source_id IN ({ids})",
              name=f"alerts_{tag}")
    n = query(f"SELECT source_id, dr3_source_id FROM gaiadr4.dr3_neighbourhood "
              f"WHERE probable_match = 'true' AND source_id IN ({ids})", name=f"dr3nb_{tag}")
    f = query(f"SELECT source_id, hybrid_frequency, ls_frequency, ls_frequency_fap_log10_g_fov AS log_fap "
              f"FROM gaiadr4.vari_classifier_feature WHERE source_id IN ({ids})", name=f"feat_{tag}")
    out = pd.DataFrame({"source_id": list(source_ids)})
    if len(f):
        # Huijse+2026 Sect 4.2.3: folding frequencies 11.5-12.5 /d (~3x spin) are sampling artefacts;
        # also flag other spin harmonics (4n /d, +-0.15).
        hf = f["hybrid_frequency"]
        f["spin_artefact"] = (hf > 3.5) & ((hf / 4.0 - np.round(hf / 4.0)).abs() * 4.0 < 0.15)
        out = out.merge(f.groupby("source_id").first().reset_index(), how="left")
    if len(a):
        out = out.merge(a.groupby("source_id")["alert_name"].first().reset_index(), how="left")
    if len(n):
        out = out.merge(n.groupby("source_id")["dr3_source_id"].first().reset_index(), how="left")
        # A left merge with missing ids makes the column float64, which silently corrupts 19-digit ids
        # (found in audit 2026-12-06: 41/54 ids wrong). Keep it as nullable integer.
        out["dr3_source_id"] = out["dr3_source_id"].astype("Int64")
    return out


def check(df):
    rows = []
    for r in df.itertuples():
        ra, dec = to_j2000(float(r.ra), float(r.dec), float(getattr(r, "pmra", np.nan)),
                           float(getattr(r, "pmdec", np.nan)))
        o = lookup(int(r.source_id), ra, dec)
        s, v = o.get("simbad") or {}, o.get("vsx") or {}
        rows.append({"source_id": r.source_id, "simbad_id": s.get("main_id"), "simbad_otype": s.get("otype"),
                     "simbad_nbref": s.get("nbref"), "vsx_name": v.get("Name"),
                     "vsx_type": v.get("VariabilityType"),
                     "simbad_checked": "simbad" in o, "vsx_checked": "vsx" in o,
                     "novelty_err": o.get("simbad_err") or o.get("vsx_err")})
    return df.merge(pd.DataFrame(rows), on="source_id", how="left")
