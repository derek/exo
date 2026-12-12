import json,glob,numpy as np,pandas as pd
S=pd.read_csv('data6/per_star.csv').set_index('kepoi')
rows=[]
for fn in glob.glob('data7/raw_json/*.json'):
    r=json.load(open(fn));n=r['kepoi']
    if n not in S.index or not S.loc[n,'measured']: continue
    med=S.loc[n,'null_med']
    for c in r['cases']:
        d=c.get('mask_cat_dchi2')
        rows.append(dict(kepoi=n,moon_re=c['moon_re'],q=c['q'],noise=S.loc[n,'noise'],z=(d/med if d is not None and np.isfinite(d) else np.nan)))
D=pd.DataFrame(rows);D['valid']=D.z.notna();D['caught']=D.z>2.45
D.to_csv('data7/planted_cases.csv',index=False)
def wil(k,n,z=1.96):
    if n==0:return(np.nan,np.nan)
    p=k/n;dd=1+z*z/n;c=(p+z*z/(2*n))/dd;h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/dd;return max(0,c-h),min(1,c+h)
def table(sub,lab):
    print('\n==',lab,'(%d stars, %d valid planted cases; invalid %d)'%(sub.kepoi.nunique(),sub.valid.sum(),(~sub.valid).sum()))
    xs=[];ys=[]
    for rad,g in sub[sub.valid].groupby('moon_re'):
        k=int(g.caught.sum());n=len(g);lo,hi=wil(k,n);xs.append(rad);ys.append(k/n)
        print('  %.2f Re: %3d/%3d = %4.1f%% (%.0f-%.0f%%) on %d stars'%(rad,k,n,100*k/n,100*lo,100*hi,g.kepoi.nunique()))
    ys=np.array(ys);xs=np.array(xs);ok=np.where(ys>=.5)[0]
    if len(ok):
        j=ok[0]; x50=xs[j] if j==0 else xs[j-1]+(0.5-ys[j-1])/(ys[j]-ys[j-1])*(xs[j]-xs[j-1]); print('  50%% at %.2f Re'%x50)
    else: print('  50 pct not reached up to %.2f Re'%xs.max())
table(D,'all measured stars')
table(D[D.noise<=150],'noise <= 150 ppm (my measure)')
table(D[D.noise>150],'noise > 150 ppm')
# stars that can hold 2 Re moons = those with valid 2.0 case
