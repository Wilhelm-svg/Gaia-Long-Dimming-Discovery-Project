"""Download arXiv HTML full texts for DR4 papers; extract 'left for the community' sentences.
Output: scratch/dr4_fulltext/<id>.txt (plain text) and scratch/dr4_leftover.txt (extracted sentences).
Usage: python scratch/dr4_fulltext.py id1 id2 ...   (>= 3.5 s between requests)
"""
import os, re, sys, time, html, urllib.request

D = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(D, "dr4_fulltext")
os.makedirs(OUTD, exist_ok=True)
PHRASES = re.compile(r"(communit|future work|beyond the scope|left for|leave (?:this|it|for)|encourag|"
                     r"not (?:been )?(?:yet )?explored|unexplored|future release|DR5|further investigation|"
                     r"not attempted|not exploited|we did not|we do not (?:attempt|search|investigate)|"
                     r"remains? to be|open question|caveat|should be treated with caution|not (?:yet )?been (?:searched|studied|investigated))",
                     re.I)


def text_of(aid):
    fn = os.path.join(OUTD, aid + ".txt")
    if os.path.exists(fn):
        return open(fn, encoding="utf-8").read(), False
    req = urllib.request.Request(f"https://arxiv.org/html/{aid}v1", headers={"User-Agent": "research-script"})
    raw = urllib.request.urlopen(req, timeout=120).read().decode("utf-8", "replace")
    raw = re.sub(r"(?s)<(script|style|math).*?</\1>", " ", raw)
    t = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    t = re.sub(r"\s+", " ", t)
    open(fn, "w", encoding="utf-8").write(t)
    return t, True


with open(os.path.join(D, "dr4_leftover.txt"), "a", encoding="utf-8") as out:
    for aid in sys.argv[1:]:
        try:
            t, fresh = text_of(aid)
        except Exception as ex:
            out.write(f"### {aid} ERROR {ex}\n")
            continue
        body = t.rsplit(" References ", 1)[0] if " References " in t else t
        sents = re.split(r"(?<=[.!?])\s+", body)
        hits = [s for s in sents if PHRASES.search(s) and 30 < len(s) < 600]
        out.write(f"### {aid} ({len(t)} chars, {len(hits)} hits)\n")
        for s in hits[:40]:
            out.write("- " + s.strip() + "\n")
        out.flush()
        if fresh:
            time.sleep(3.5)
print("DONE")
