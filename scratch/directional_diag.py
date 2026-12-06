import hashlib, pandas as pd
inj=pd.read_parquet('results/injection_trials.parquet')
def directional(d): return (d.n_g>=40)&(d.g_range>.45)&(d.g_skew>1.2)&(d.g_abbe<.65)
inj['v5']=directional(inj)
t=inj[(inj.kind=='dimming')&(inj.depth>=1)&inj.duration.between(100,700)]
n=inj[inj.kind.isin(['null','brightening'])]
print('injection development: target recall',t.v5.mean(),'null',n.v5.mean())
print(n.groupby(['kind','shape']).v5.mean().to_string())
a=pd.read_csv('results/validation_v1.csv'); a['half']=[int(hashlib.md5(x.encode()).hexdigest(),16)%2 for x in a.Name]
sig=(a.g_range>.45)&(a.g_skew>1.2)&(a.g_abbe<.65)
base=a['n_g>=40']&a.ruwe&a['ipd_mp<=5']&a['G<19.5']&a.extgal&a.scan_angle_ok
# no class veto: ordinary class is ranking info, not an event veto
for h in (0,1):
 x=a[a.half==h]; p=(base&sig)[x.index]; print('alerts half',h,int(p.sum()),'/',len(x),p.mean())
print('DONE')
