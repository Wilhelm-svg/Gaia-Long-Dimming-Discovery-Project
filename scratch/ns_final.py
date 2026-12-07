"""#54c final: (a) recovery of El-Badry+2024 (2405.00089, 21 NS + candidates) by our DR4 NS_CANDIDATE class;
(b) the new list = NS candidates in no DR4 paper, no DR3 list (Shahaf+2023 table, El-Badry+2024, 2209.00828,
2309.15143) and not in SIMBAD; ROBUST_NS flag from src/ns_pop.py."""
import pandas as pd

ids = pd.read_csv("results/dr3_cc_ids.csv", dtype={"source_id": "int64"})
eb = set(ids[ids.refs.str.contains("2405.00089")].source_id)
a = pd.read_parquet("data/dr4_nss_astro.parquet")
q = a[(a.significance >= 20) & (a.parallax / a.parallax_error >= 20) & (a.period < 1500)]
tri = pd.read_csv("results/astro_triage.csv", dtype={"source_id": "int64"})
vet = pd.read_csv("results/astro_vet.csv", dtype={"source_id": "int64"})
ebq = eb & set(q.source_id)
print(f"El-Badry+2024 ids in HTML: {len(eb)}; with a DR4 quality orbit (P < 1500 d): {len(ebq)}")
for name, s in [("triage NS/BH (any)", set(tri[tri.cls != "WD_LIKE"].source_id)),
                ("triage any class (M2 > m1)", set(tri.source_id)), ("vetted clean NS", set(vet[vet.cls == "NS_CANDIDATE"].source_id))]:
    print(f"  recovered in {name}: {len(ebq & s)} / {len(ebq)}")
rob = pd.read_csv("results/ns_robust.csv", dtype={"source_id": "int64"})
v = vet[vet.cls == "NS_CANDIDATE"].copy()
v["in_dr3_lists"] = v.source_id.isin(ids.source_id)
v["in_simbad"] = v.simbad_id.fillna("").astype(str).str.len() > 0
v["in_dr4_papers"] = v.in_papers.fillna("").astype(str).str.len() > 0
v["robust_ns"] = v.source_id.isin(rob.source_id)
new = v[~v.in_dr3_lists & ~v.in_simbad & ~v.in_dr4_papers]
print(f"clean NS candidates {len(v)}: in DR3 lists {v.in_dr3_lists.sum()}, SIMBAD {v.in_simbad.sum()}, DR4 papers {v.in_dr4_papers.sum()}")
print(f"NEW: {len(new)}; ROBUST (M2 - 2 sigma >= 1.3): {new.robust_ns.sum()}; robust and M2 >= 1.5: {(new.robust_ns & (new.M2_dark >= 1.5)).sum()}")
new.sort_values("M2_dark", ascending=False).to_csv("results/ns_candidates_new.csv", index=False)
print("DONE")
