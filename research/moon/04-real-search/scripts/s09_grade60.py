import json,glob,numpy as np,pandas as pd
cand=pd.read_csv('group60/cand_cdpp60.csv').set_index('kepoi_name')
rows=[];nullz=[]
for fn in sorted(glob.glob('data8/raw_json/*.json')):
    r=json.load(open(fn)); n=r['kepoi']
    d=np.array([c['dchi2'] if c['dchi2'] is not None else np.nan for c in r['cases']],float); d=d[np.isfinite(d)]
    A=r['A'].get('dchi2') if r.get('A_ok') else None
    Ai=r.get('A_inner',{}).get('dchi2')
    med=np.median(d) if len(d)>=40 else np.nan
    meas=len(d)>=40 and A is not None and med>0
    z=A/med if meas else np.nan
    if meas: nullz+=list(d/med)
    rows.append(dict(kepoi=n,disp=cand.loc[n,'koi_disposition'],P=cand.loc[n,'koi_period'],kepmag=cand.loc[n,'koi_kepmag'],noise=cand.loc[n,'my_cdpp'],n_nulls=len(d),n_trans=r['n_transits_in_span'],A=A,A_inner=Ai,null_med=med,ratio=z,measured=meas,fired=bool(meas and z>2.45),moon_re=r['A'].get('moon_re'),q=r['A'].get('q'),neighbours=len(r['neighbours'])))
D=pd.DataFrame(rows);D.to_csv('data8/per_star.csv',index=False)
m=D[D.measured];nz=np.array(nullz)
print('stars',len(D),'measured',len(m),'unmeasured',len(D)-len(m))
print('fired',m.fired.sum(),list(m[m.fired].kepoi))
print('null draws above 2.45x: %.2f%% of %d'%(100*(nz>2.45).mean(),len(nz)))
print('ratio quantiles',m.ratio.quantile([.5,.9,.95]).round(2).to_dict())
for lab,s in (('noise<=150',m[m.noise<=150]),('noise>150',m[m.noise>150])): print(lab,len(s),'fired',s.fired.sum())
print(D[~D.measured][['kepoi','n_nulls','n_trans','A','null_med']].to_string())
print(m.sort_values('ratio',ascending=False).head(8)[['kepoi','disp','P','noise','n_trans','A','A_inner','null_med','ratio','moon_re','q','neighbours']].round(2).to_string())
