import glob, pandas as pd, numpy as np
rows=[]
for f in glob.glob('data/lc/*.parquet'):
 d=pd.read_parquet(f); g=d.g_mag.to_numpy(float); t=d.g_obs_time.to_numpy(float); ok=np.isfinite(g)&np.isfinite(t)
 if ok.sum()<40: continue
 q=np.quantile(g[ok],[.05,.95]); rows.append((f,ok.sum(),q[1]-q[0],g[ok].max()-g[ok].min()))
x=pd.DataFrame(rows,columns=['f','n','amp','range'])
print(x.describe().to_string()); print('quiet amp<.05',sum(x.amp<.05)); print(x.sort_values('amp').head(20).to_string(index=False)); print('DONE')
