import pandas as pd
d = pd.read_parquet("data/cache/schema_halpha.parquet")
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 160); pd.set_option("display.max_rows", 200)
open("scratch/kb07_halpha_schema_out.txt", "w", encoding="utf-8").write(d.to_string())
print("DONE")
