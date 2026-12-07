import glob, os
print("triage phot cached:", len(glob.glob("data/cache/triage54_phot_*.parquet")))
print("last good TAP:", open("data/cache/_tap_last_good.txt").read() if os.path.exists("data/cache/_tap_last_good.txt") else "")
print("DONE")
