"""List the Gaia DR4 bulk-download bucket behind the ESA CDN (S3 API at gaia-dr4.eu-1.cdn77-storage.com)
and look for the epoch photometry partitions: names, sizes, how files map to source_id ranges."""
import re
import sys
import requests

S3 = "https://gaia-dr4.eu-1.cdn77-storage.com/"


def ls(prefix, maxkeys=60):
    r = requests.get(S3, timeout=60, params={"prefix": prefix, "delimiter": "/"})
    dirs = re.findall(r"<Prefix>([^<]+)</Prefix>", r.text)
    keys = re.findall(r"<Key>([^<]+)</Key>\s*(?:<LastModified>[^<]*</LastModified>)?\s*(?:<ETag>[^<]*</ETag>)?\s*<Size>(\d+)</Size>", r.text)
    if not keys:
        keys = [(k, "?") for k in re.findall(r"<Key>([^<]+)</Key>", r.text)]
    return r.status_code, [d for d in dirs if d != prefix], keys[:maxkeys], r.text[:300]


for p in sys.argv[1:] or ["", "Gaia/", "Gaia/gdr4/"]:
    s, dirs, keys, head = ls(p)
    print(f"== {p!r} HTTP {s}: {len(dirs)} dirs, {len(keys)} keys")
    print("  dirs:", dirs[:60])
    for k, sz in keys[:20]:
        print("  ", k, sz)
    if s != 200:
        print("  ", head)
print("DONE")
