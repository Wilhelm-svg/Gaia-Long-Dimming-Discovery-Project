"""Gaia DR4 epoch photometry from the ESA bulk-download CDN, as a second route next to DataLink.

Why: DataLink and the ESA TAP returned HTTP 503 for hours on 2026-12-07, while the bulk repository
(https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/, S3 listing at
gaia-dr4.eu-1.cdn77-storage.com) served files normally. The files have the same columns as DataLink.

Layout (found from the file list and parquet footers, 2026-12-07):
  data/region=<code>/sector_NNN/EpochPhotometry_<code>_NNN_MMM.parquet, 33,470 files, ~220 MB each.
  <code> is a nested HEALPix cell: first character = base pixel (0-9, A, B), then one base-4 digit per
  level. Dense sky is split deeper (e.g. region=000 is level 2, region=0010 level 3). The level-12 nested
  index of a source is source_id >> 35. Within a region the files are sorted by source_id, and each file
  has a few row groups with source_id min/max statistics.
Access: binary search over a region's files using footers only (~66 kB each, cached), then read only the
row group(s) containing the target and only the needed columns, over HTTP range requests.
Light curves are written to data/lc/<source_id>.parquet, the DataLink cache, so the rest of the
pipeline uses them unchanged. Usage: python src/gaia_bulk.py <source_id> [...]
"""
import bisect
import io
import json
import sys
import threading
import time

import pandas as pd
import pyarrow.parquet as pq
import requests

import lightcurves
from tap import CACHE

BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/"
LIST = CACHE / "gdr4_epoch_photometry_files.txt"
FOOT = CACHE / "gdr4_epoch_photometry_footers.json"
# Other bulk products with the same region/sector layout (checked 2026-12-07: RvsEpochParametersSingle has
# 793 region directories and its own _data_file_sizes.txt). product -> (base URL, file list, footer cache)
PRODUCTS = {
    "photometry": (BASE, LIST, FOOT),
    "rv_single": ("https://cdn.gea.esac.esa.int/Gaia/gdr4/Spectroscopy/RvsEpochParametersSingle/",
                  CACHE / "gdr4_rv_single_files.txt", CACHE / "gdr4_rv_single_footers.json"),
    # whole-table scans (scan()): ARI answers range queries on vari_* tables in ~600-900 s whatever the
    # range, i.e. a full scan per query (2026-12-07), so 48 chunked queries cost 48 full scans
    "vari_classifier": ("https://cdn.gea.esac.esa.int/Gaia/gdr4/Variability/VariClassifierResult/",
                        CACHE / "gdr4_vari_classifier_files.txt", None),
    "vari_summary": ("https://cdn.gea.esac.esa.int/Gaia/gdr4/Variability/VariSummary/",
                     CACHE / "gdr4_vari_summary_files.txt", None),
    "vari_sts": ("https://cdn.gea.esac.esa.int/Gaia/gdr4/Variability/VariShortTimescale/",
                 CACHE / "gdr4_vari_sts_files.txt", None),
    # astrophysical parameters: ARI has no ap_xp; all of these are on the CDN in the same layout
    "ap_hot": ("https://cdn.gea.esac.esa.int/Gaia/gdr4/Astrophysical_parameters/ApHot/",
               CACHE / "gdr4_ap_hot_files.txt", CACHE / "gdr4_ap_hot_footers.json"),
    "ap_emission": ("https://cdn.gea.esac.esa.int/Gaia/gdr4/Astrophysical_parameters/ApEmission/",
                    CACHE / "gdr4_ap_emission_files.txt", CACHE / "gdr4_ap_emission_footers.json"),
    "ap_xp": ("https://cdn.gea.esac.esa.int/Gaia/gdr4/Astrophysical_parameters/ApXp/",
              CACHE / "gdr4_ap_xp_files.txt", CACHE / "gdr4_ap_xp_footers.json"),
}
# small new-in-DR4 variability tables (4-94 MB each, scratch/cdn_sizes.py): read whole with scan()
for _p in ["VariCompactCompanion", "VariPlanetaryTransit", "VariMicrolensing", "VariFlaringStar", "VariEclipsingBinary",
           "Non-single_stars/NssTwoBodyOrbit"]:
    _f, _n = _p.split("/") if "/" in _p else ("Variability", _p)
    PRODUCTS[_n] = (f"https://cdn.gea.esac.esa.int/Gaia/gdr4/{_f}/{_n}/", CACHE / f"gdr4_{_n}_files.txt", None)


def file_list(product):
    """[(relative path, size)] of every data file of a bulk product (cached list)."""
    base, lst, _ = PRODUCTS[product]
    if not lst.exists():
        lst.write_text(requests.get(base + "_data_file_sizes.txt", timeout=300).text)
    out = []
    for line in lst.read_text().splitlines():
        if line.strip() and "\t" in line:
            path, size = line.split("\t")
            out.append((path[2:] if path.startswith("./") else path, int(size)))
    return out


def scan(product, cols, keep, name, workers=8, limit=None):
    """Read only `cols` from every file of `product`, keep the rows selected by keep(DataFrame) -> mask,
    and cache each file's result (data/cache/scan_<name>/), so a rerun resumes. Returns all kept rows."""
    from concurrent.futures import ThreadPoolExecutor
    base = PRODUCTS[product][0]
    outdir = CACHE / f"scan_{name}"
    outdir.mkdir(parents=True, exist_ok=True)
    fl = file_list(product)[:limit]
    stats = {"bytes": 0, "rows": 0}

    def one(item):
        path, size = item
        out = outdir / (path.replace("/", "_") + ".parquet")
        if out.exists():
            return pd.read_parquet(out)
        if size < 30e6:  # small file: one GET beats one range request per column chunk (latency-bound,
            # 2026-12-07: NssTwoBodyOrbit 14 columns ran at ~10 files/min with ranges)
            for k in range(4):
                try:
                    r = requests.get(base + path, timeout=300)
                    r.raise_for_status()
                    break
                except Exception:
                    if k == 3:
                        raise
                    time.sleep(10 * (k + 1))
            f, nbytes = io.BytesIO(r.content), len(r.content)
        else:
            f = HTTPRange(base + path, size)
            nbytes = None
        pf = pq.ParquetFile(f)
        parts = []
        for k in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(k, columns=cols).to_pandas()
            stats["rows"] += len(t)
            parts.append(t[keep(t)])
        d = pd.concat(parts, ignore_index=True)
        d.to_parquet(out, index=False)
        stats["bytes"] += nbytes if nbytes is not None else f.fetched
        return d

    t0 = time.time()
    res = []
    with ThreadPoolExecutor(workers) as ex:
        for i, d in enumerate(ex.map(one, fl)):
            res.append(d)
            if (i + 1) % 50 == 0 or i + 1 == len(fl):
                print(f"  {i + 1}/{len(fl)} files, {stats['rows']:,} rows read, {stats['bytes'] / 1e9:.2f} GB, "
                      f"{sum(len(x) for x in res):,} kept, {time.time() - t0:.0f}s", flush=True)
    return pd.concat(res, ignore_index=True)
# Only the columns the pipeline reads (alert_census.event_features): each column chunk is ~5 MB per row
# group, so 10 columns cost ~45 MB per row group instead of ~110 MB for all 23.
COLS = ["source_id", "transit_id", "g_obs_time", "g_mag", "g_flux_over_error", "bp_mag", "bp_flux_over_error",
        "rp_mag", "rp_flux_over_error", "transit_proc_flags"]
_lock = threading.Lock()


class HTTPRange(io.RawIOBase):
    """Seekable read-only file over HTTP Range requests (pyarrow reads footers and column chunks)."""

    def __init__(self, url, size=None):
        self.url, self.pos, self.fetched = url, 0, 0
        self.size = size or int(requests.head(url, timeout=60).headers["Content-Length"])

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
        for attempt in range(4):
            try:
                r = requests.get(self.url, headers={"Range": f"bytes={self.pos}-{end}"}, timeout=300)
                r.raise_for_status()
                break
            except Exception:
                if attempt == 3:
                    raise
                time.sleep(5 * (attempt + 1))
        b = r.content
        self.pos += len(b)
        self.fetched += len(b)
        self.requests = getattr(self, "requests", 0) + 1
        if DEBUG:
            print(f"    GET {len(b) / 1e3:.0f} kB at {self.pos - len(b)} ({r.elapsed.total_seconds():.1f}s)",
                  file=sys.stderr, flush=True)
        return b

    def readinto(self, buf):
        b = self.read(len(buf))
        buf[:len(b)] = b
        return len(b)


DEBUG = False
WORKERS = 8  # parallel row-group downloads (one connection gave ~1.9 MB/s: 65 MB in 35 s)


def files(product="photometry"):
    """{region code: [(relative path, size), ...] sorted by name} from the bulk file list (cached)."""
    base, lst, _ = PRODUCTS[product]
    if not lst.exists():
        lst.write_text(requests.get(base + "_data_file_sizes.txt", timeout=300).text)
    out = {}
    for line in lst.read_text().splitlines():
        if not line.strip():
            continue
        path, size = line.split("\t")
        path = path[2:] if path.startswith("./") else path
        out.setdefault(path.split("/")[1].split("=")[1], []).append((path, int(size)))
    return {k: sorted(v) for k, v in out.items()}


def region_code(source_id, level):
    h = int(source_id) >> 35  # nested HEALPix level 12
    code = "0123456789AB"[h >> 24]  # 12 base pixels of 4**12 = 2**24 level-12 cells each
    for lv in range(1, level + 1):
        code += str((h >> 2 * (12 - lv)) & 3)
    return code


def region_of(source_id, regions):
    for level in range(12, 0, -1):  # deepest matching region
        c = region_code(source_id, level)
        if c in regions:
            return c
    raise KeyError(f"no bulk region for {source_id}")


def _footers(product="photometry"):
    """Footer cache. A corrupt file (written non-atomically by parallel threads before 2026-12-07) is
    renamed to .bad and rebuilt: it is only a cache of public file metadata."""
    foot = PRODUCTS[product][2]
    if not foot.exists():
        return {}
    try:
        return json.loads(foot.read_text())
    except json.JSONDecodeError:
        foot.replace(foot.with_suffix(".bad"))
        print("  footer cache was corrupt: set aside as .bad, rebuilding", flush=True)
        return {}


def footer(path, size, cache, product="photometry"):
    """Row-group source_id ranges of one file: [[min, max, row_group], ...] (cached on disk)."""
    base, _, foot = PRODUCTS[product]
    if path not in cache:
        pf = pq.ParquetFile(HTTPRange(base + path, size))
        md, i = pf.metadata, pf.schema_arrow.get_field_index("source_id")
        cache[path] = [[md.row_group(k).column(i).statistics.min, md.row_group(k).column(i).statistics.max, k]
                       for k in range(md.num_row_groups)]
        with _lock:  # merge with what other threads/processes saved; atomic replace
            disk = _footers(product)
            disk.update(cache)
            tmp = foot.with_suffix(".tmp")
            tmp.write_text(json.dumps(disk))
            tmp.replace(foot)
    return cache[path]


def locate(source_id, regions, cache, product="photometry"):
    """(path, size, row groups) holding source_id, by binary search over the region's files."""
    fl = regions[region_of(source_id, regions)]
    lo, hi = 0, len(fl) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        rgs = footer(*fl[mid], cache, product)
        if source_id < rgs[0][0]:
            hi = mid - 1
        elif source_id > rgs[-1][1]:
            lo = mid + 1
        else:
            return fl[mid][0], fl[mid][1], [k for a, b, k in rgs if a <= source_id <= b]
    return None


G_COLS = ["source_id", "g_obs_time", "g_mag"]  # progressive filtering: ~15 MB per row group
LC_G = CACHE.parent / "lc_g"  # G-only light curves, kept apart so they never stand in for full ones


def fetch(source_ids, cols=None, outdir=None, product="photometry"):
    """Bulk-route equivalent of lightcurves.fetch: writes <outdir>/<sid>.parquet for every source found
    (default: all pipeline columns into data/lc). Sources sharing a file and row group are read
    together. Returns {sid: DataFrame}. product="rv_single" reads epoch RVs (cols=None: all columns)."""
    base = PRODUCTS[product][0]
    if product == "photometry":
        cols, outdir = cols or COLS, outdir or lightcurves.LC
    outdir.mkdir(parents=True, exist_ok=True)
    todo = sorted(int(s) for s in source_ids if not (outdir / f"{int(s)}.parquet").exists())
    regions, cache = files(product), _footers(product)
    groups = {}
    from concurrent.futures import ThreadPoolExecutor
    t0 = time.time()
    with ThreadPoolExecutor(WORKERS) as ex:  # footer binary searches in parallel (~1 s per footer read)
        locs = list(ex.map(lambda s: locate(s, regions, cache, product), todo))
    print(f"  located {sum(l is not None for l in locs)}/{len(todo)} in {time.time() - t0:.0f}s", flush=True)
    for s, loc in zip(todo, locs):
        if loc is None:
            print(f"  {s}: not in the bulk files (no epoch photometry)", flush=True)
            continue
        path, size, rgs = loc
        groups.setdefault((path, size, tuple(rgs)), []).append(s)
    def read(item):
        (path, size, rgs), sids = item
        t0 = time.time()
        f = HTTPRange(base + path, size)
        tab = pq.ParquetFile(f).read_row_groups(list(rgs), columns=cols).to_pandas()
        d = tab[tab.source_id.isin(sids)]
        for sid, g in d.groupby("source_id"):
            g.to_parquet(outdir / f"{int(sid)}.parquet", index=False)
        print(f"  {path.split('/')[-1]} rg {list(rgs)}: {len(sids)} sources, {d.source_id.nunique()} found, "
              f"{f.fetched / 1e6:.0f} MB in {time.time() - t0:.0f}s", flush=True)

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(WORKERS) as ex:
        list(ex.map(read, groups.items()))
    return {int(s): pd.read_parquet(outdir / f"{int(s)}.parquet")
            for s in source_ids if (outdir / f"{int(s)}.parquet").exists()}


if __name__ == "__main__":
    print({k: len(v) for k, v in fetch([int(x) for x in sys.argv[1:]]).items()})
    print("DONE")
