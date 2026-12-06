import glob, sys
sys.stdout.reconfigure(encoding="utf-8")
terms = ["6242819219114445696", "6105361848823945600", "6851924437285662592", "5761985432616501376", "6087055289459376256"]
for f in glob.glob("scratch/**/*.txt", recursive=True):
    try:
        t = open(f, encoding="utf-8", errors="ignore").read()
    except Exception:
        continue
    if len(t) < 50000:
        continue
    for term in terms:
        i = t.find(term)
        if i >= 0:
            print(f, term, "::", " ".join(t[max(0, i - 400):i + 400].split()))
print("DONE")
