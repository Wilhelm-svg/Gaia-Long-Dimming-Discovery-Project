"""Which catalogues does NOIRLab Data Lab serve (any Gaia DR4? multi-epoch photometry?)."""
import sys

sys.path.insert(0, "src")
import noirlab  # noqa: E402

d = noirlab.query("SELECT schema_name FROM tap_schema.schemas ORDER BY schema_name")
print(len(d), "schemas:", ", ".join(d.schema_name.astype(str)))
t = noirlab.query("SELECT schema_name, table_name FROM tap_schema.tables WHERE schema_name LIKE 'gaia%' OR schema_name LIKE 'nsc%' "
                  "OR schema_name LIKE 'ls_dr1%' ORDER BY table_name")
print(t.to_string(index=False))
print("DONE")
