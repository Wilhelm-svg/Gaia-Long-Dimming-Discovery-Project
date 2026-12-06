"""Trace the HTTP requests the bulk route makes for one source (Gaia19dpn), step by step."""
import sys
import time
sys.path.insert(0, "src")
import gaia_bulk as gb

gb.DEBUG = True
s = 6099341507268272384
t0 = time.time()
regions = gb.files()
print("file list", f"{time.time()-t0:.1f}s", flush=True)
reg = gb.region_of(s, regions)
print("region", reg, "files", len(regions[reg]), flush=True)
cache = gb._footers()
loc = gb.locate(s, regions, cache)
print("located", loc, f"{time.time()-t0:.1f}s", flush=True)
import pyarrow.parquet as pq
path, size, rgs = loc
f = gb.HTTPRange(gb.BASE + path, size)
pf = pq.ParquetFile(f)
md = pf.metadata.row_group(rgs[0])
for i in range(md.num_columns):
    c = md.column(i)
    print(f"  col {c.path_in_schema}: {c.total_compressed_size/1e6:.1f} MB, has page index "
          f"{getattr(c, 'has_offset_index', '?')}", flush=True)
t1 = time.time()
sid = pf.read_row_group(rgs[0], columns=["source_id"]).column(0).to_numpy()
print("source_id column read", f"{time.time()-t1:.1f}s", f"{f.fetched/1e6:.1f} MB", "requests", f.requests, flush=True)
print("DONE")
