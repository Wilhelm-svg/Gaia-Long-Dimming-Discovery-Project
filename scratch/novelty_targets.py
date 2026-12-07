"""Collect every open candidate into results/novelty_targets.csv (source_id, name, channel) for ads_check."""
import pandas as pd

R = "results/"
rows = []
w = pd.read_csv(R + "wrcat_match.csv", dtype={"source_id": "int64"})
for s in w[(w.role == "candidate") & w.wr_els & ~w.match].source_id:
    rows.append((s, "", "WR"))
k = pd.read_csv(R + "rv_kepler.csv", dtype={"source_id": "int64"})
for r in k[k.name.isin(["TYC 6191-151-1", "BD-06  5173", "TYC 4797-1158-1", "TYC 2363-1395-1", "HD 314256"])].itertuples():
    rows.append((r.source_id, " ".join(r.name.split()), "SB1"))
rows.append((4124383293997895552, "", "BLAP"))
rows.append((3401898906303342848, "ATO J080.1171+20.4853", "high_fM"))
for s in pd.read_csv(R + "sdb_new_candidates.csv", dtype={"source_id": "int64"}).source_id:
    rows.append((s, "", "sdB"))
c = pd.read_csv(R + "candidates.csv")
print(list(c.columns))
tcol = next((x for x in c.columns if x.lower() in ("tier", "evidence_tier")), None)
if tcol and "source_id" in c:
    for r in c[c[tcol].astype(str).isin(["A", "B"])].itertuples():
        name = r.Name if "Name" in c else ""  # Gaia alert name, e.g. Gaia20dhm
        rows.append((int(r.source_id), name if isinstance(name, str) else "", f"dimming_{getattr(r, tcol)}"))
d = pd.DataFrame(rows, columns=["source_id", "name", "channel"]).drop_duplicates("source_id")
d.to_csv(R + "novelty_targets.csv", index=False)
print(d.channel.value_counts().to_string())
print("DONE")
