import os, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dr4_fulltext")
t = open(os.path.join(D, "2612.03624.txt"), encoding="utf-8").read()
out = [f"len {len(t)}", f"References idx {[m.start() for m in re.finditer(' References ', t)]}",
       f"community idx {[m.start() for m in re.finditer('communit', t)][:20]}"]
for m in list(re.finditer("communit", t))[:5]:
    out.append(repr(t[max(0, m.start()-300): m.start()+200]))
open(os.path.join(os.path.dirname(D), "dr4_dbg.txt"), "w", encoding="utf-8").write("\n".join(out))
