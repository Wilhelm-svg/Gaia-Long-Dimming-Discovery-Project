import re, pathlib
root = pathlib.Path(".")
names = sorted(p.name for p in (root / "data/cache").iterdir())
print([n for n in names if n.startswith(("schema", "ztfobj", "sesame", "vet", "neowise_59", "neowise_61", "neowise_42", "allwise_59", "allwise_61", "allwise_42"))])
pat = re.compile(r"gaiadr[34]\.[a-z_]+|neowiser[a-z_0-9]*|allwise_p3as_psd|fp_psc|ivoa\.[a-z_]+")
found = set()
for p in list((root / "src").rglob("*.py")) + list((root / "scratch").rglob("*.py")):
    found |= set(pat.findall(p.read_text(errors="ignore")))
print(sorted(found))
for n in names:
    if n.startswith("schema") and n.endswith(".adql"):
        print(n, (root / "data/cache" / n).read_text()[:300].replace("\n", " "))
