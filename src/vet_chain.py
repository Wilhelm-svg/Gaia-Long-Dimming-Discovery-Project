"""One-pass vetting chain for a candidate list (built from what failed or passed in vetting_log.md).

Steps, cheapest first (progressive filtering):
 1. KNOWN   : SIMBAD entry via Sesame (Gaia DR3 id) or VSX/known status in the input file.
 2. CROWDED : a Gaia DR4 neighbour within 3" with G < target G + 1 (the 5876039904137191040 lesson).
 3. ZTF     : DR24 object stats (dec > -30). 'confirmed' = variable in ZTF; 'not variable' counts against.
Verdict column `vet`: KNOWN_VAR / CROWDED / ZTF_VARIABLE / ZTF_FLAT / NO_ZTF; `known_obj` marks
sources in SIMBAD whose type does not imply variability (their event may still be new).
ZTF_VARIABLE and NO_ZTF are worth a person's (or sub-agent's) time. ZTF_VARIABLE only means
"variable in ZTF", not "same event confirmed".
Usage: python src/vet_chain.py results/<x>_candidates.csv [max_n]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from known_check import cached_sesame, dr3_id
from tap import RESULTS, query
from xverify import ztf_stats

# SIMBAD object types that already describe variability or youth (SIMBAD otype list). Types ending in
# '?' (candidates, e.g. 'LP?', 'Y*?') are treated the same.
VAR_OTYPES = {"V*", "Ir*", "Er*", "Ro*", "Pu*", "LP*", "Mi*", "RR*", "Ce*", "cC*", "dS*", "EB*", "El*",
              "Or*", "TT*", "Y*O", "Ae*", "BY*", "RS*", "CV*", "No*", "Fl*", "gD*", "RC*", "sr*", "a2*",
              "WD*", "BD*", "PN", "Be*", "Sy*", "XB*", "SN*", "AGN", "QSO", "Sy1", "Sy2", "Bla", "BLL"}


def neighbours(cand, tag):
    """One Gaia query for all candidates: sources within 3" of any candidate."""
    circles = " OR ".join(f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra},{r.dec},{3/3600}))"
                          for r in cand.itertuples())
    return query(f"SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE {circles}",
                 name=f"nb3_{tag}")


def neowise_check(sid, ra, dec):
    """Southern channel (ZTF is blind at dec < -30). NEOWISE visits each source about every 6 months
    with about 12 exposures per visit, 2014-2024. Visit medians of W1; NEOWISE_VARIABLE if the spread of
    visit medians > 0.3 mag AND > 5 x the median per-visit standard error. Caveat: the WISE beam is
    about 6", so in crowded fields a neighbour can produce or hide the variability."""
    import wise
    try:
        nw = wise.neowise(sid, ra, dec)
    except Exception as e:
        return {"neowise_err": str(e)[:80]}
    nw = nw[(nw["qual_frame"] > 0) & nw["w1mpro"].notna()] if len(nw) else nw
    if len(nw) < 20:
        return {"neowise_n": len(nw)}
    nw = nw.assign(visit=(nw["mjd"] // 60).astype(int))
    v = nw.groupby("visit")["w1mpro"].agg(["median", "std", "size"])
    v = v[v["size"] >= 4]
    if len(v) < 4:
        return {"neowise_n": len(nw)}
    spread = float(v["median"].max() - v["median"].min())
    sem = float((v["std"] / np.sqrt(v["size"])).median())
    var = spread > 0.3 and spread > 5 * sem
    return {"neowise_n": len(nw), "neowise_visits": len(v), "w1_visit_spread": round(spread, 3),
            "w1_visit_sem": round(sem, 3), "neowise_verdict": "NEOWISE_VARIABLE" if var else "NEOWISE_FLAT"}


def main(path, max_n=60):
    cand = pd.read_csv(path, dtype={"source_id": "int64"}).head(max_n)
    tag = Path(path).stem
    nb = neighbours(cand, tag)
    rows = []
    for r in cand.itertuples():
        sid, ra, dec, g = int(r.source_id), float(r.ra), float(r.dec), float(r.gmag)
        row = {"source_id": sid, "ra": ra, "dec": dec, "gmag": g}
        s = cached_sesame(dr3_id(sid))
        row["simbad"] = s.get("otype")
        row["simbad_ids"] = "; ".join(s.get("ids", [])[:4])
        known_file = str(getattr(r, "status", "")) == "known"
        sep = np.hypot((nb.ra - ra) * np.cos(np.radians(dec)), nb.dec - dec) * 3600
        close = nb[(nb.source_id != sid) & (sep < 3) & (nb.phot_g_mean_mag < g + 1)]
        row["n_bright_nb3"] = len(close)
        # Event-level novelty (audit 2026-12-06): only a SIMBAD *variable/young* type, or a VSX/known flag
        # from the input, makes the behaviour known. PM*, Em*, LM*, '*' etc. are known objects whose
        # variability may still be unreported -> KNOWN_OBJ, still vetted further.
        known_var = bool(row["simbad"]) and (row["simbad"] in VAR_OTYPES or row["simbad"].endswith("?"))
        row["known_obj"] = bool(row["simbad"]) and not known_var
        if known_var or known_file:
            row["vet"] = "KNOWN_VAR"
        elif len(close):
            row["vet"] = "CROWDED"
        elif dec < -30:
            row.update(neowise_check(sid, ra, dec))
            row["vet"] = row.get("neowise_verdict", "NO_ZTF")
        else:
            try:
                z = ztf_stats(sid, ra, dec).get("ztf", {})
            except Exception as e:
                z = {}
                row["ztf_err"] = str(e)[:80]
            if isinstance(z, dict) and z:
                best = max(z.values(), key=lambda v: v["nobs"])
                row.update(ztf_nobs=best["nobs"], ztf_rms=best["rms"], ztf_err_med=best["err"],
                           ztf_range=round(best["max"] - best["median"], 2), ztf_skew=best["skew"])
                row["vet"] = "ZTF_VARIABLE" if any(v["variable"] for v in z.values()) else "ZTF_FLAT"
            else:
                row["vet"] = "NO_ZTF"
        rows.append(row)
        print(json.dumps(row, default=str), flush=True)
    out = pd.DataFrame(rows)
    f = RESULTS / f"{tag}_vet.csv"
    out.to_csv(f, index=False)
    print(out["vet"].value_counts().to_string())
    print("->", f)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 60)
    print("DONE")
