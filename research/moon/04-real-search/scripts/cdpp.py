import numpy as np, pandas as pd, sys
def cdpp6(t,f):
    # rough 6-hour noise: 12 consecutive-cadence block means of a 1-day median-filtered flux, robust sd (ppm)
    med=pd.Series(f).rolling(49,center=True,min_periods=10).median().to_numpy()
    r=f/med-1; r=r[np.isfinite(r)]
    n=len(r)//12; b=r[:n*12].reshape(n,12).mean(1)
    return 1e6*1.4826*np.median(np.abs(b-np.median(b)))
if __name__=='__main__':
    csv,lc=sys.argv[1:3]; d=pd.read_csv(csv); o=[]
    for r in d.itertuples():
        z=np.load('%s/%s.npz'%(lc,r.kepoi_name)); o.append(cdpp6(z['t'],z['f']))
    d['my_cdpp']=o; d.to_csv(sys.argv[3],index=False)
