"""Novelty / independent-evidence check of candidates against named VizieR catalogues (ids found through
the IVO registry on GAVO DC, scratch/registry_search.py), through the working VizieR mirrors (src/vizier.py).
Each (star, catalogue) gets MATCH, NONE or ERROR; ERROR is never counted as NONE.
Positive controls are run with the candidates (e.g. SIMBAD-known hot subdwarfs for the SDB check), so a
silent failure would show as a low control match rate.
Output: results/catalog_check_<name>.csv. Usage: python src/catalog_check.py <sdb|rcb|rv>
"""
import sys
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from tap import RESULTS, save_csv
from vizier import VizierError, cone

CATS = {
    "sdb": ["J/A+A/621/A38", "J/A+A/662/A40", "J/A+A/635/A193", "J/A+A/693/A245", "J/A+A/710/A319", "J/A+A/711/A217"],
    "rcb": ["J/A+A/635/A14", "J/AJ/156/148"],
    "sdbxp": ["J/A+A/621/A38", "J/A+A/662/A40", "J/A+A/635/A193", "J/A+A/693/A245", "J/A+A/710/A319", "J/A+A/711/A217"],
    "rv": ["B/sb9", "B/sbx", "J/other/RAA/19.64", "III/286"],
}


def targets(name):
    if name in ("sdb", "rcb"):
        d = pd.read_csv(RESULTS / "rare_dr4_unique.csv", dtype={"source_id": "int64"})
        cls = name.upper()
        new = d[(d.cls == cls) & d.simbad_id.isna()].assign(role="candidate")
        known = d[(d.cls == cls) & d.simbad_id.notna()].sample(min(30, int(((d.cls == cls) & d.simbad_id.notna()).sum())),
                                                                random_state=1).assign(role="control")
        return pd.concat([new, known])[["source_id", "ra", "dec", "gmag", "bp_rp", "role", "simbad_id", "simbad_otype"]]
    if name == "sdbxp":  # trial #65; controls = SIMBAD-known hot subdwarfs inside the same ESP-HS selection
        d = pd.read_csv(RESULTS / "sdb_xp.csv", dtype={"source_id": "int64"})
        new = d[d.role == "candidate"]
        kn = d[d.simbad_otype.fillna("").str.contains(r"HS|sd", regex=True)]  # SIMBAD codes are HS*/HS?: the
        # first version matched "sd" only and ran with no controls at all
        both = pd.concat([new, kn.sample(min(30, len(kn)), random_state=1).assign(role="control")])
        return both[["source_id", "ra", "dec", "gmag", "bp_rp", "role", "simbad_id", "simbad_otype"]]
    c = pd.read_csv(RESULTS / "rv_candidates_checked.csv", dtype={"source_id": "int64"})
    c["role"] = c.status.map({"BINARITY_UNKNOWN": "candidate"}).fillna("control")  # known SBs = controls
    return c[["source_id", "ra", "dec", "gmag", "bp_rp", "role", "simbad_id", "simbad_otype"]]


def check(args):
    r, cat = args
    try:
        m = cone(cat, r.ra, r.dec, 3.0)
        return {"source_id": r.source_id, "cat": cat, "result": "MATCH" if len(m) else "NONE",
                "sep": float(m["_r"].iloc[0]) if len(m) and "_r" in m else None}
    except VizierError as e:
        return {"source_id": r.source_id, "cat": cat, "result": "ERROR", "error": str(e)[:120]}


def main(name):
    t = targets(name)
    jobs = [(r, c) for r in t.itertuples() for c in CATS[name]]
    print(f"{len(t)} stars x {len(CATS[name])} catalogues = {len(jobs)} cones; roles {t.role.value_counts().to_dict()}", flush=True)
    from progress import Progress
    p = Progress(len(jobs), f"cones ({name})")
    rows = []
    with ThreadPoolExecutor(4) as ex:
        for x in ex.map(check, jobs):  # progress bar: the first version ran 30+ min with no output at all
            rows.append(x)
            p.tick()
    res = pd.DataFrame(rows)
    w = res.pivot(index="source_id", columns="cat", values="result").reset_index()
    d = t.merge(w, on="source_id", how="left")
    cats = CATS[name]
    d["n_match"] = (d[cats] == "MATCH").sum(axis=1)
    d["n_error"] = (d[cats] == "ERROR").sum(axis=1)
    d["novel_in_catalogues"] = (d.n_match == 0) & (d.n_error == 0)
    save_csv(d, RESULTS / f"catalog_check_{name}.csv")
    print(res.result.value_counts().to_dict())
    if (res.result == "ERROR").any():
        print("errors:", res[res.result == "ERROR"].error.value_counts().head(5).to_dict())
    print(d.groupby("role")[cats].apply(lambda x: (x == "MATCH").mean().round(2)).to_string())
    print(d.groupby("role").agg(n=("source_id", "size"), any_match=("n_match", lambda x: int((x > 0).sum())),
                                 novel=("novel_in_catalogues", "sum"), with_error=("n_error", lambda x: int((x > 0).sum()))).to_string())
    print("DONE")


if __name__ == "__main__":
    main(sys.argv[1])
