import sys, textwrap; sys.path.insert(0, "src")
from tap import query
c = query("SELECT column_name, datatype, description FROM tap_schema.columns WHERE table_name = 'gaiadr4.science_alerts'",
          name="schema_science_alerts")
for r in c.itertuples():
    print(r.column_name, r.datatype, "::", textwrap.shorten(str(r.description), 150))
n = query("SELECT COUNT(*) AS n FROM gaiadr4.science_alerts", name="count_alerts")
print(n)
print("DONE")
