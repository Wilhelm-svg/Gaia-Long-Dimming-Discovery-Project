import sys; sys.path.insert(0, "src")
from tap import query
d = query("SELECT table_name, column_name, description FROM tap_schema.columns "
          "WHERE table_name LIKE 'gaiadr4.%' AND (column_name LIKE '%alpha%' OR description LIKE '%H-alpha%' "
          "OR description LIKE '%Halpha%' OR description LIKE '%H alpha%')", name="schema_halpha", refresh=True)
import pandas as pd; pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 140)
print(d.to_string())
t = query("SELECT table_name, description FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4.%'", name="schema_tables4")
print(t.to_string())
print("DONE")
