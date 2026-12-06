import pandas as pd
d=pd.read_csv('results/alert_long_dimmers.csv',dtype={'source_id':'int64'})
names=['Gaia17akq','Gaia19apf','Gaia19dss']
o=d[d.Name.isin(names)].rename(columns={'RaDeg':'ra','DecDeg':'dec','HistoricMag':'gmag'})
o.to_csv('results/top_alert_long_dimmers.csv',index=False)
print(o[['Name','source_id','ra','dec','gmag','Comment']].to_string(index=False)); print('DONE')
