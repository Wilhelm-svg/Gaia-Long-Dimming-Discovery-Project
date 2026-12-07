"""NOIRLab Data Lab REST answered 401 "security token is invalid" (round 6): the REST query manager needs a
token. The astro-datalab client uses the public anonymous token for unauthenticated users; try it."""
import requests

for tok in ["anonymous.0.0.anon_access"]:
    try:
        r = requests.get("https://datalab.noirlab.edu/query/query",
                         params={"sql": "SELECT ra, dec FROM allwise.source LIMIT 2", "ofmt": "csv", "out": "", "async": "false"},
                         headers={"X-DL-AuthToken": tok, "User-Agent": "dl-client"}, timeout=300)
        print(tok, r.status_code, " ".join(r.text[:200].split()), flush=True)
    except Exception as e:
        print(tok, type(e).__name__, str(e)[:200], flush=True)
print("DONE")
