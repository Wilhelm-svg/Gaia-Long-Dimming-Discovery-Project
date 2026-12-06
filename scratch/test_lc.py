import sys, time
sys.path.insert(0, "src")
import lightcurves

ids = [135446088793984, 501617820551552, 695479759968512]
t = time.time()
lcs = lightcurves.fetch(ids)
print(f"fetched {len(lcs)} in {time.time()-t:.0f}s")
for sid, df in lcs.items():
    print(sid, df.shape, list(df.columns)[:25])
    lightcurves.plot(sid, df, f"test {sid}", f"scratch/lc_test_{sid}.png")
assert len(lcs) == 3, "light curve fetch incomplete"
print("LC TEST PASS")
