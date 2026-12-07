import re
t = open("data/cache/wrcat_0.html", encoding="utf-8").read()
th = re.findall(r"<th[^>]*>(.*?)</th>", t, re.S)
print(len(th), th[:40])
rows = re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S)
print(len(rows))
for r in rows[1:4]:
    print([re.sub("<[^>]+>", "", c).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)])
print("DONE")
