"""Read ONE bulk EpochPhotometry parquet footer over HTTP range requests: schema, row groups, and
source_id min/max per row group. Also print the columns of a cached DataLink light curve (data/lc)."""
import glob
import io
import time

import pandas as pd
import pyarrow.parquet as pq
import requests

URL = ("https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/data/region=000/sector_001/"
       "EpochPhotometry_000_001_001.parquet")


class HTTPRange(io.RawIOBase):
    """Minimal seekable read-only file over HTTP Range requests; counts bytes fetched."""

    def __init__(self, url):
        self.url, self.pos, self.fetched = url, 0, 0
        self.size = int(requests.head(url, timeout=60).headers["Content-Length"])

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off)
        return self.pos

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        if n == 0 or self.pos >= self.size:
            return b""
        end = min(self.pos + n, self.size) - 1
        r = requests.get(self.url, headers={"Range": f"bytes={self.pos}-{end}"}, timeout=120)
        b = r.content
        self.pos += len(b)
        self.fetched += len(b)
        return b

    def readinto(self, buf):
        b = self.read(len(buf))
        buf[:len(b)] = b
        return len(b)


t0 = time.time()
f = HTTPRange(URL)
pf = pq.ParquetFile(f)
md = pf.metadata
print(f"size {f.size/1e6:.0f} MB, rows {md.num_rows}, row groups {md.num_row_groups}, fetched {f.fetched/1e3:.0f} kB in {time.time()-t0:.1f}s")
print(pf.schema_arrow)
sid_col = pf.schema_arrow.get_field_index("source_id")
for i in range(min(md.num_row_groups, 5)):
    st = md.row_group(i).column(sid_col).statistics
    print("rg", i, md.row_group(i).num_rows, st.min if st else None, st.max if st else None,
          f"{md.row_group(i).total_byte_size/1e6:.1f} MB")
st0, stN = md.row_group(0).column(sid_col).statistics, md.row_group(md.num_row_groups - 1).column(sid_col).statistics
print("file source_id range", st0.min, stN.max, "hpx12", st0.min >> 35, stN.max >> 35)
fs = glob.glob("data/lc/*.parquet")
if fs:
    d = pd.read_parquet(fs[0])
    print("cached DataLink LC columns:", list(d.columns), len(d))
print("DONE")
