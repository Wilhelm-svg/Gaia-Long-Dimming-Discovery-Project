"""Root-cause test for Gaia DataLink (ESA docs, 'Datalink products serialisation', 2026-12-02): DR4 expects
DATA_STRUCTURE = DATAMODEL_GAIA / DATAMODEL_STANDARD (not INDIVIDUAL, which our probe sent), RELEASE='Gaia DR4',
the bare source_id, and returns a zip/gzip archive by default (an archive with no member looks like an empty
body). Test the documented parameter set for three products with Gaia BH1 (4373465352415301632)."""
import io
import zipfile
import gzip

import requests

URL = "https://gea.esac.esa.int/data-server/data"
SID = "4373465352415301632"
for rt in ["EPOCH_PHOTOMETRY", "EPOCH_PARAMETERS_RVS_SINGLE", "EPOCH_ASTROMETRY"]:
    for ds in ["DATAMODEL_GAIA", "DATAMODEL_STANDARD"]:
        p = {"RETRIEVAL_TYPE": rt, "ID": SID, "RELEASE": "Gaia DR4", "DATA_STRUCTURE": ds, "FORMAT": "csv",
             "LINKING_PARAMETER": "SOURCE_ID", "VALID_DATA": "false"}
        for method in ("POST", "GET"):
            try:
                r = (requests.post(URL, data=p, timeout=300) if method == "POST" else requests.get(URL, params=p, timeout=300))
                b = r.content
                kind = "zip" if b[:2] == b"PK" else "gzip" if b[:2] == b"\x1f\x8b" else "text"
                info = ""
                if kind == "zip":
                    z = zipfile.ZipFile(io.BytesIO(b))
                    names = z.namelist()
                    first = z.read(names[0]) if names else b""
                    if first[:2] == b"\x1f\x8b":
                        first = gzip.decompress(first)
                    info = f"members {names[:3]}; first member {len(first)} B, {first.count(b'\\n')} lines"
                elif kind == "gzip":
                    t = gzip.decompress(b)
                    info = f"gunzip {len(t)} B, {t.count(b'\\n')} lines"
                else:
                    info = " ".join(r.text[:200].split())
                print(f"{rt:28s} {ds:19s} {method}: HTTP {r.status_code}, {len(b)} B, {kind}; {info}", flush=True)
            except Exception as e:
                print(f"{rt:28s} {ds:19s} {method}: ERROR {type(e).__name__} {str(e)[:120]}", flush=True)
print("DONE")
