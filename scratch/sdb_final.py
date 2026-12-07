"""#48/#49 combined: new hot-subdwarf candidates = DR4 SDB class, not in SIMBAD, not in any of 6 hot-subdwarf
catalogues (all 6 checks done, no ERROR), with GALEX UV excess. Also reports how many lack GALEX coverage."""
import pandas as pd

c = pd.read_csv("results/catalog_check_sdb.csv", dtype={"source_id": "int64"})
u = pd.read_csv("results/uv_excess.csv", dtype={"source_id": "int64"})[["source_id", "nuv_mag", "fuv_mag", "uv_excess", "verdict"]]
r = pd.read_csv("results/rare_dr4_unique.csv", dtype={"source_id": "int64"})[["source_id", "p_class", "l", "b", "parallax", "plx_snr", "ruwe"]]
d = c[c.role == "candidate"].merge(u, on="source_id", how="left").merge(r, on="source_id", how="left")
print("catalogue status:", {"in a catalogue": int((d.n_match > 0).sum()), "novel (all checks done)": int(d.novel_in_catalogues.sum()),
                            "check incomplete": int(((d.n_match == 0) & (d.n_error > 0)).sum())})
print(pd.crosstab(d.novel_in_catalogues, d.verdict.fillna("NO_GALEX")).to_string())
best = d[d.novel_in_catalogues & (d.verdict == "UV_EXCESS")].sort_values("uv_excess")
best.to_csv("results/sdb_new_candidates.csv", index=False)
print(f"\nnew hot-subdwarf candidates with UV excess: {len(best)}")
print("G:", best.gmag.quantile([.05, .5, .95]).round(2).to_dict(), "BP-RP:", best.bp_rp.quantile([.05, .5, .95]).round(2).to_dict())
print("|b|:", pd.cut(best.b.abs(), [0, 5, 10, 20, 30, 90]).value_counts().sort_index().to_dict())
print(best[["source_id", "ra", "dec", "gmag", "bp_rp", "nuv_mag", "fuv_mag", "uv_excess", "p_class", "plx_snr"]].head(25).round(2).to_string(index=False))
print("DONE")
