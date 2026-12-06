import sys, textwrap; sys.path.insert(0, "src")
from tap import query
t = query("SELECT table_name, description FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4.%'", name="schema_tables4")
for r in t.itertuples():
    print(r.table_name, "::", textwrap.shorten(str(r.description), 230))
c = query("SELECT column_name, datatype, description FROM tap_schema.columns WHERE table_name = 'gaiadr4.ap_xp_epoch'",
          name="schema_ap_xp_epoch")
print("\n== ap_xp_epoch columns")
for r in c.itertuples():
    print(r.column_name, r.datatype, "::", textwrap.shorten(str(r.description), 160))
c = query("SELECT column_name, datatype, description FROM tap_schema.columns WHERE table_name = 'gaiadr4.ap_emission'",
          name="schema_ap_emission")
print("\n== ap_emission columns")
for r in c.itertuples():
    print(r.column_name, r.datatype, "::", textwrap.shorten(str(r.description), 160))
print("DONE")
