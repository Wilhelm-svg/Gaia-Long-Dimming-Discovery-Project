import pathlib, time
with open("scratch/kb07_ls_out.txt", "w") as f:
    for p in sorted(pathlib.Path("data/cache").glob("kb07_*")) + sorted(pathlib.Path("data").glob("kb07_*")) + sorted(pathlib.Path("data/ztf").glob("*")):
        f.write(f"{p} {p.stat().st_size} {time.ctime(p.stat().st_mtime)}\n")
    for n in ["5959498364248569088", "6129723521808742656", "4268452092069152000"]:
        for pre in ["allwise_", "neowise_"]:
            p = pathlib.Path(f"data/cache/{pre}{n}.parquet")
            f.write(f"{p} {p.exists()}\n")
        p = pathlib.Path(f"data/asassn/{n}.csv"); f.write(f"{p} {p.exists()}\n")
