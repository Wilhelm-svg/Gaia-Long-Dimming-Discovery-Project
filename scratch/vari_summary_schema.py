import sys;sys.path.insert(0,'src')
from tap import query
c=query("SELECT column_name, datatype, description FROM tap_schema.columns WHERE table_name='gaiadr4.vari_summary'",name='schema_vari_summary')
for r in c.itertuples():
 print(r.column_name,r.datatype,'::',r.description)
print('DONE')
