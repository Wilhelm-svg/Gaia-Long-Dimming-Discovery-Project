import os, glob
for p in glob.glob("data/*.parquet") + [d for d in glob.glob("data/cache/scan_*") if os.path.isdir(d)]:
    if os.path.isdir(p):
        s = sum(os.path.getsize(os.path.join(p, f)) for f in os.listdir(p))
    else:
        s = os.path.getsize(p)
    print(f"{s / 1e6:9.1f} MB  {p}")
print("DONE")
