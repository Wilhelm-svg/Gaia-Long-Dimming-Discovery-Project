import pandas as pd
c = pd.read_csv("results/astro_vet.csv", dtype={"source_id": "int64"})
ns = c[c.cls == "NS_CANDIDATE"]
inp = ns.in_papers.fillna("").astype(str).str.len() > 0
sim = ns.simbad_id.fillna("").astype(str).str.len() > 0
print(f"clean NS candidates {len(ns)}; in DR4 papers {inp.sum()}; in SIMBAD {sim.sum()}")
for m in [1.3, 1.5, 1.7, 2.0]:
    x = ns[(ns.M2_dark >= m) & ~inp]
    print(f"M2_dark >= {m}: {len(x)} not in papers, {int((x.simbad_id.fillna('').astype(str).str.len() == 0).sum())} also not in SIMBAD")
new = ns[(ns.M2_dark >= 1.5) & ~inp & ~sim].sort_values("M2_dark", ascending=False)
new.to_csv("results/ns_candidates_new.csv", index=False)
print("median P", new.period.median(), "median G", new.gmag.median(), "median M2", new.M2_dark.median())
print("DONE")
