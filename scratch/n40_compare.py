"""Trial #40 N1/N2: NEOWISE verdicts before (evidence_pre40.csv) vs after the nearest-detection fix."""
import pandas as pd

a = pd.read_csv("results/evidence_pre40.csv", dtype={"source_id": "int64"})
b = pd.read_csv("results/evidence.csv", dtype={"source_id": "int64"})
m = a[["source_id", "Name", "neowise", "neowise_depth", "neowise_null"]].merge(
    b[["source_id", "neowise", "neowise_depth", "neowise_null", "neowise_blend"]], on="source_id", suffixes=("_old", "_new"))
for n in ["Gaia19dpn", "Gaia20emj"]:
    print("N1", m[m.Name == n].to_dict("records"))
print("N2 crosstab old -> new:")
print(pd.crosstab(m.neowise_old, m.neowise_new).to_string())
c = m[m.neowise_old == "CONFIRMS"]
print(f"old CONFIRMS {len(c)}: still CONFIRMS {(c.neowise_new == 'CONFIRMS').sum()}, of which blended "
      f"{(c.neowise_new.eq('CONFIRMS') & c.neowise_blend.fillna(False)).sum()}")
print(c[c.neowise_new != "CONFIRMS"][["Name", "neowise_new", "neowise_depth_old", "neowise_depth_new", "neowise_blend"]].to_string())
print("blended stars:", int(b.neowise_blend.fillna(False).sum()), "of", int(b.neowise_blend.notna().sum()))
nul = b.neowise_null.dropna()
print(f"null false-confirm new {int((nul == 'CONFIRMS').sum())}/{len(nul)}")
print("DONE")
