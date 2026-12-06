import pandas as pd
f = "results/dimming_review_pool_candidates.csv"
raw = open(f).read().splitlines()
hdr = raw[0].split(","); i_s, i_d = hdr.index("source_id"), hdr.index("dr3_source_id")
for line in raw[1:6]:
    c = line.split(",")
    print("raw text  source_id:", c[i_s], " dr3_source_id:", c[i_d])
d = pd.read_csv(f)
print(d[["source_id", "dr3_source_id"]].dtypes.to_dict())
bad = sum(int(a) != int(b) for a, b in zip(d.source_id, d.dr3_source_id) if pd.notna(b))
print("rows where int(dr3_source_id) != source_id:", bad, "of", d.dr3_source_id.notna().sum())
print("DONE")
