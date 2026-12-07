"""Why does a 3-id DataLink POST hang? Time 1 id vs 3 ids (same parameters as src/datalink.py), 120 s timeout."""
import time

import requests

URL = "https://gea.esac.esa.int/data-server/data"
base = {"RETRIEVAL_TYPE": "EPOCH_PHOTOMETRY", "RELEASE": "Gaia DR4", "DATA_STRUCTURE": "DATAMODEL_GAIA",
        "FORMAT": "csv", "LINKING_PARAMETER": "SOURCE_ID", "VALID_DATA": "false"}
for ids in ["4373465352415301632", "4373465352415301632,5870569352746779008",
            "4373465352415301632,5870569352746779008,4318465066420528000"]:
    for method in ["POST", "GET"]:
        t0 = time.time()
        try:
            r = requests.request(method, URL, **({"data": {**base, "ID": ids}} if method == "POST" else {"params": {**base, "ID": ids}}),
                                 timeout=120)
            print(f"{method} n={ids.count(',') + 1}: HTTP {r.status_code} {len(r.content)} B {r.headers.get('Content-Type')} "
                  f"{time.time() - t0:.1f}s first={r.content[:60]!r}", flush=True)
        except Exception as e:
            print(f"{method} n={ids.count(',') + 1}: {type(e).__name__} {time.time() - t0:.1f}s", flush=True)
print("DONE")
