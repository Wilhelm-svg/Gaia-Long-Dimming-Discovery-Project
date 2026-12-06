import pandas as pd
d=pd.read_parquet('results/injection_trials.parquet'); n=d[d.kind.isin(['null','brightening'])]
print(n.groupby(['kind','shape'])[['v3','v4']].mean().to_string())
print('\nby brightening depth/duration')
print(n[n.kind=='brightening'].groupby(['depth','duration'])[['v3','v4']].mean().round(3).to_string())
print('DONE')
