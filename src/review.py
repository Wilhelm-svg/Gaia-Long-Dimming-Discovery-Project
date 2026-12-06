"""Review the top-N novelty candidates from a scored sample.

1. Take the N highest kNN scores among sources with well-measured latent positions.
2. Novelty check (SIMBAD + VSX + Gaia alerts + DR3 match).
3. "Uncatalogued" = no VSX variable within 3" AND SIMBAD absent or only a generic star
   type (otype '*', i.e. a survey entry with no variability classification).
4. For uncatalogued ones: Gaia DR4 epoch photometry (DataLink) and ZTF light curves.
Outputs results/<stem>_candidates.csv, results/<stem>_candidates.md, results/lc/*.png
Usage: python src/review.py results/<stem>_scored.parquet [N] [score_col]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import lightcurves
import novelty
from tap import RESULTS

GENERIC_OTYPES = {"*", "**", ""}


def main(path, n=40, col="knn_score"):
    df = pd.read_parquet(path)
    ok = df["ze_mean"] <= df["ze_mean"].quantile(0.90) if "ze_mean" in df else slice(None)
    cand = df[ok].nlargest(n, col).copy()
    cand["rank"] = range(1, len(cand) + 1)
    stem = Path(path).stem.replace("_scored", "")
    cand = novelty.check(cand)
    try:
        cand = cand.merge(novelty.gaia_context(cand["source_id"], stem), on="source_id", how="left")
    except Exception as e:
        print("gaia context failed:", e)
    if "alert_name" not in cand:
        cand["alert_name"] = None
    # NB: with pandas' string dtype, astype(str) keeps NaN, so normalise explicitly.
    otype = cand["simbad_otype"].astype(object).where(cand["simbad_otype"].notna(), "").astype(str).str.strip()
    generic = otype.isin(GENERIC_OTYPES)
    cand["uncatalogued"] = cand["vsx_name"].isna() & cand["alert_name"].isna() & generic
    # Never call something new unless both catalogues were actually queried (no assumptions).
    cand["uncatalogued"] &= cand["simbad_checked"].fillna(False).astype(bool) & cand["vsx_checked"].fillna(False).astype(bool)
    cand["status"] = np.where(cand["uncatalogued"], "NEW?",
                              np.where(~cand["simbad_checked"].fillna(False).astype(bool) & cand["vsx_name"].isna()
                                       & cand["alert_name"].isna(), "not in VSX; SIMBAD unchecked", "known"))
    if "spin_artefact" in cand:  # sampling artefact, not a novelty (Huijse+2026 Sect 4.2.3)
        cand["uncatalogued"] &= ~cand["spin_artefact"].fillna(False).astype(bool)
    # Independent light curves for NEW? and for "not in VSX; SIMBAD unchecked" (pending the SIMBAD check).
    new = cand[cand["status"] != "known"]
    print(f"{len(cand)} candidates; status counts {cand['status'].value_counts().to_dict()}; "
          f"VSX matches {cand['vsx_name'].notna().sum()}, SIMBAD checked {int(cand['simbad_checked'].sum())}", flush=True)

    out = RESULTS
    (out / "lc").mkdir(parents=True, exist_ok=True)
    try:
        lcs = lightcurves.fetch(new["source_id"].head(50).tolist())
    except Exception as e:
        print("Gaia light-curve fetch failed:", str(e)[:150])
        lcs = {}
    # Independent light curves are fetched in verify.py (ASAS-SN V3, all-sky). ZTF's API was too slow
    # from here (timeouts), so it is no longer called during review.
    zcount = {}
    cand["ztf_n"] = np.nan

    lines = [f"# Novelty candidates from {stem} (top {n} by {col})", "",
             f"Uncatalogued: {len(new)} of {len(cand)}", "",
             "| rank | source_id | G | BP-RP | plx/err | RUWE | DR4 class | score | SIMBAD | otype | VSX | alert | status | ZTF n | LC |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in cand.itertuples():
        png = ""
        if int(r.source_id) in lcs:
            png = f"lc/{int(r.source_id)}.png"
            lightcurves.plot(r.source_id, lcs[int(r.source_id)],
                             f"Gaia DR4 {r.source_id}  G={r.gmag:.2f}  class={r.best_class}  rank={r.rank}",
                             out / png)
            png = f"![lc]({png})"
        lines.append(f"| {r.rank} | {r.source_id} | {r.gmag:.2f} | {r.bp_rp:.2f} | {r.plx_snr:.1f} | {r.ruwe:.2f} | "
                     f"{r.best_class} | {getattr(r, col):.2f} | {r.simbad_id} | {r.simbad_otype} | "
                     f"{r.vsx_name} {r.vsx_type} | {r.alert_name} | {r.status} | "
                     f"{getattr(r, 'ztf_n', '')} | {png} |")
    cand.drop(columns=[c for c in cand.columns if c.startswith("ze") and c[2:].isdigit()], errors="ignore") \
        .to_csv(out / f"{stem}_candidates.csv", index=False)
    (out / f"{stem}_candidates.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(lcs)} Gaia light curves fetched (DataLink); independent checks run in verify.py")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 40,
         sys.argv[3] if len(sys.argv) > 3 else "knn_score")
