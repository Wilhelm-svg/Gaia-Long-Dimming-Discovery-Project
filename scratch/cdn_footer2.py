"""Learn the EpochPhotometry partitioning empirically: footers (66 kB each) of a spread of files.
Prints per file: rows, source_id min/max, number of distinct HEALPix-12 cells in its row-group stats,
and the VOParquet metadata header text that may describe the partitioning."""
import sys
sys.path.insert(0, "scratch")
import pyarrow.parquet as pq
from cdn_footer import HTTPRange  # noqa: E402  (module also runs its own demo; cheap)

B = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/"
names = [l.split("\t")[0][2:] for l in open("data/cache/gdr4_epoch_photometry_files.txt") if l.strip()]
regions = sorted({n.split("/")[1] for n in names})
print("files", len(names), "regions", len(regions), regions[:10], regions[-10:])
pick = [names[0], names[1], names[12], names[len(names) // 4], names[len(names) // 2], names[-1]]
for n in pick:
    pf = pq.ParquetFile(HTTPRange(B + n))
    md = pf.metadata
    i = pf.schema_arrow.get_field_index("source_id")
    st = [md.row_group(k).column(i).statistics for k in range(md.num_row_groups)]
    print(n, md.num_rows, "rg", md.num_row_groups, "sid", st[0].min, st[-1].max)
meta = pq.ParquetFile(HTTPRange(B + names[0])).schema_arrow.metadata
txt = meta.get(b"IVOA.VOTable-Parquet.content", b"").decode()
import re
print(re.sub(r"\s+", " ", txt)[:3000])
print("DONE")
