"""VizieR cone queries through the working mirrors (2026-12-07 service matrix, results/service_matrix.csv):
vizier.idia.ac.za and vizier.cfa.harvard.edu answer the classic ASU CGI in 1-4 s, while CDS Strasbourg (and
TAPVizieR everywhere) is down after the October 2026 incident.

Root cause of the earlier "VizieR down everywhere": (1) astroquery reads its server once at import, so
setting conf.server later still sent queries to CDS; (2) the all-catalogue cone (no -source) is heavy and
timed out on CfA. Fix: plain HTTP to the mirror with a named catalogue (-source), patient retries, cache.
A failed query raises VizierError; callers must record "not done", never "no match" (#49 lesson).
"""
import hashlib
import io
import time

import pandas as pd
import requests

from tap import CACHE

MIRRORS = ["https://vizier.idia.ac.za", "https://vizier.cfa.harvard.edu", "https://vizier.cds.unistra.fr"]
DIR = CACHE / "vizier"


class VizierError(RuntimeError):
    pass


def cone(source, ra, dec, radius_arcsec=3.0, columns="**", max_rows=20, tries=6):
    """Rows of VizieR table `source` (e.g. 'J/A+A/662/A40/table') within radius of (ra, dec), sorted by
    distance (_r column, arcsec). Empty DataFrame = the query worked and found nothing."""
    DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"{source}|{ra:.6f}|{dec:.6f}|{radius_arcsec}|{columns}".encode()).hexdigest()[:20]
    f = DIR / f"{key}.tsv"
    if f.exists():
        txt = f.read_text(encoding="utf-8")
        if "Error=Table or Catalog not found" not in txt:  # cached before the 2026-12-08 fix: not a result
            return _parse(txt)
        f.unlink()
    params = {"-source": source, "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": radius_arcsec, "-out": columns,
              "-out.max": max_rows, "-out.add": "_r", "-sort": "_r", "-oc.form": "dec"}
    last = None
    for attempt in range(tries):
        for m in MIRRORS:
            try:
                r = requests.get(f"{m}/viz-bin/asu-tsv", params=params, timeout=120)
                if r.status_code == 200 and "VizieR Astronomical Server" in r.text[:400]:
                    # VizieR 7.6 reports a wrong catalogue id as "#INFO\tError=Table or Catalog not found"
                    # (not "#***"); that was silently read as "no match" (found 2026-12-08, #64b)
                    errs = [l for l in r.text.splitlines() if l.startswith("#***") or l.startswith("#INFO\tError=")]
                    if errs:  # e.g. an unknown catalogue: a real error, not "no match". Mirrors differ in
                        # what they hold (J/A+A/711/A217: missing on IDIA, present on CfA), so try the others
                        last = f"{m}: {' '.join(errs)[:200]}"
                        continue
                    f.write_text(r.text, encoding="utf-8")
                    return _parse(r.text)
                last = f"{m}: HTTP {r.status_code}"
            except Exception as e:
                last = f"{m}: {str(e)[:80]}"
        if last and "not found" in last:
            raise VizierError(f"{source}: not on any mirror ({last})")
        time.sleep(15 * (attempt + 1))  # patience: mirrors are shared and busy
    raise VizierError(f"{source} at {ra:.5f} {dec:+.5f}: all mirrors failed ({last})")


def _parse(text):
    """ASU-TSV may hold several tables (one per catalogue table), each with its own header, units and
    dashes lines; parse them separately and stack them (the first version assumed one table and crashed
    with 'Expected 26 fields, saw 132')."""
    parts, cur, name = [], [], None
    for l in text.splitlines() + ["#Table\tEND:"]:
        if l.startswith("#Table"):
            if cur:
                parts.append((name, cur))
            cur, name = [], l.split("\t")[-1].strip(":") if "\t" in l else l
        elif l and not l.startswith("#"):
            cur.append(l)
    out = []
    for name, lines in parts:
        if len(lines) < 3:  # header, units, dashes and no data rows
            continue
        rows = [x for x in lines[3:] if not x.startswith("---")]
        if rows:
            out.append(pd.read_csv(io.StringIO("\n".join([lines[0]] + rows)), sep="\t").assign(_table=name))
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()
