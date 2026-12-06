"""Trial #43 O1/O2: verdicts before (results/*_pre43.csv) vs after the open-ended-baseline rule, per survey.
O1: null-window false-confirmation rate per survey after the change (<= 0.05). O2: ends_faint rows that changed."""
import pandas as pd

R = "results/"
pairs = {"skymapper": ("evidence_pre43.csv", "evidence.csv"), "neowise": ("evidence_pre43.csv", "evidence.csv"),
         "ztf": ("evidence_ztf_pre43.csv", "evidence_ztf.csv"), "asassn": ("evidence_asassn_pre43.csv", "evidence_asassn.csv"),
         "atlas": ("evidence_atlas_pre43.csv", "evidence_atlas.csv")}
cen = pd.concat([pd.read_csv(R + f, usecols=["Name", "ends_faint"]) for f in
                 ("alert_census.csv", "alert_census_post.csv", "alert_census_scan.csv")]).drop_duplicates("Name")
for s, (a, b) in pairs.items():
    try:
        old, new = pd.read_csv(R + a), pd.read_csv(R + b)
    except FileNotFoundError as e:
        print(s, "missing", e.filename)
        continue
    if s not in new:
        print(s, "no column")
        continue
    m = old[["Name", s]].merge(new[["Name", s, f"{s}_null"]], on="Name", suffixes=("_old", "_new")).merge(cen, on="Name", how="left")
    ef = m[m.ends_faint == True]  # noqa: E712
    ch = ef[ef[f"{s}_old"] != ef[f"{s}_new"]]
    nul = new[f"{s}_null"].dropna()
    print(f"{s}: ends_faint rows {len(ef)}, changed {len(ch)}: {ch[['Name', f'{s}_old', f'{s}_new']].values.tolist()[:12]}")
    print(f"   O1 null false-confirm {int((nul == 'CONFIRMS').sum())}/{len(nul)} = {(nul == 'CONFIRMS').mean():.3f}")
print("DONE")
