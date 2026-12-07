import pandas as pd
a = pd.read_csv("results/ap_check.csv")
print(a.groupby(["cls", "role"]).size().to_string())
print("DONE")
