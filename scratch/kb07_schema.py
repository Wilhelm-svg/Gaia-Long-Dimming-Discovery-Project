import pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 140); pd.set_option("display.max_rows", 300)
with open("scratch/kb07_schema_out.txt", "w", encoding="utf-8") as f:
    for n in ["schema_halpha", "schema_ap_xp_epoch"]:
        d = pd.read_parquet(f"data/cache/{n}.parquet")
        f.write(f"#### {n}\n{d.to_string()}\n")
print("DONE")
