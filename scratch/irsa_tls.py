"""Why do Python calls to IRSA fail (SSLEOFError: UNEXPECTED_EOF_WHILE_READING) while a browser-style fetch
works? Hypothesis: OpenSSL 3 treats a server closing TLS without close_notify as an error; the server is fine.
Test: 3 plain requests vs 3 with ssl.OP_IGNORE_UNEXPECTED_EOF."""
import ssl
import time
import requests
from requests.adapters import HTTPAdapter

URL = "https://irsa.ipac.caltech.edu/cgi-bin/DUST/nph-dust"
P = {"locstr": "10.0 -30.0 equ j2000", "regSize": "2.0"}


class EOFTolerant(HTTPAdapter):
    def init_poolmanager(self, *a, **k):
        ctx = ssl.create_default_context()
        ctx.options |= ssl.OP_IGNORE_UNEXPECTED_EOF
        k["ssl_context"] = ctx
        return super().init_poolmanager(*a, **k)


print("OpenSSL:", ssl.OPENSSL_VERSION)
for name, s in [("plain", requests.Session()), ("eof_tolerant", requests.Session())]:
    if name == "eof_tolerant":
        s.mount("https://", EOFTolerant())
    for i in range(3):
        t0 = time.time()
        try:
            r = s.get(URL, params=P, timeout=60)
            print(name, i, r.status_code, "SandF" in r.text, f"{time.time() - t0:.1f}s", flush=True)
        except Exception as e:
            print(name, i, "ERROR", type(e).__name__, str(e)[:120], f"{time.time() - t0:.1f}s", flush=True)
print("DONE")
