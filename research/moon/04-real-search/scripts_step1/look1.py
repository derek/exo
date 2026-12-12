import os,sys,json
os.environ.update(NM_LC='/mnt/project-files/exomoons/noise-model/lightcurves',NM_NBR='/mnt/project-files/exomoons/noise-model/scripts/neighbours_all.csv')
sys.argv=['x']
S='/mnt/project-files/exomoons/noise-model/scripts'
sys.path.insert(0,S)
exec(open(S+'/s06_realnull.py').read().split("if __name__")[0])
name='K00108.02'
row=next(r for r in pd.read_csv(TT+'/TTS-0306/data/koi_inputs.csv').itertuples() if r.kepoi_name==name)
D=np.load('/mnt/project-files/exomoons/noise-model/lightcurves/%s.npz'%name);t,f=D['t'],D['f']
P=float(row.koi_period);t0=float(row.koi_time0bk)+s1.BKJD_TO_BTJD
base=s1.make_case(row,kind='none');g=moons._geometry(base)
H=moons.window_half_days(base)+max(1.0,1.5*g['dur_d'])
n0=int(np.floor((t.min()-t0)/P))-1;n1=int(np.ceil((t.max()-t0)/P))+1
tc=t0+P*np.arange(n0,n1+1);real_tc=tc[(tc>t.min()-H)&(tc<t.max()+H)]
NB=pd.read_csv(os.environ['NM_NBR']);NB=NB[(NB.kepid==int(row.kepid))&(NB.kepoi_name!=name)]
bad=np.zeros(len(t),bool)
for nr in NB.itertuples():
    Pn,T0n,dn=float(nr.koi_period),float(nr.koi_time0bk)+s1.BKJD_TO_BTJD,float(nr.koi_duration)/24.
    ph=(t-T0n+.5*Pn)%Pn-.5*Pn;bad|=np.abs(ph)<.75*dn+.05
print('dur_d',g['dur_d'],'P',P,'H',H,'hillhalf',g['hill_half_d'],'cad',np.median(np.diff(t)))
cad=np.median(np.diff(t));W=2*g['dur_d']+.3
print('transit-by-transit (white noise errors from out-of-transit scatter):')
out=[]
for x in real_tc:
    m=np.abs(t-x)<=W
    if m.sum()<5: print(round(x,2),'no data',m.sum());continue
    tt,ff,bm=t[m]-x,f[m],bad[m]
    oot=np.abs(tt)>0.75*g['dur_d']+.05
    sig=np.std(ff[oot&~bm]) if (oot&~bm).sum()>5 else np.nan
    def res(p):
        dt,ks,s,b0,b1=p
        return ((b0+b1*tt/W)*moons._body(tt,dt,P/s,g['k']*ks,g['a_rs'],base.b,base.u)-ff)/sig
    from scipy.optimize import least_squares
    best=None
    for dt0 in (-.04,-.02,0,.02,.04):
        r=least_squares(res,[dt0,1,1,np.median(ff),0],bounds=([-.15,.3,.5,.9,-.01],[.15,3,2,1.1,.01]),x_scale=[.02,.2,.2,1e-3,1e-3])
        if best is None or r.cost<best.cost:best=r
    r=best
    J=r.jac;cov=np.linalg.pinv(J.T@J);e=np.sqrt(np.diag(cov))
    npts_tr=int((~oot&~bm).sum())
    print('%8.2f n=%3d intr=%3d bad=%3d sig=%.1fppm  dt=%+6.1f±%4.1f min  depth_scale=%.3f±%.3f  dur_scale=%.3f±%.3f chi2/n=%.2f'%(x,m.sum(),npts_tr,bm.sum(),sig*1e6,r.x[0]*1440,e[0]*1440,r.x[1],e[1],r.x[2],e[2],2*r.cost/m.sum()))
    out.append((x,r.x[0]*1440,e[0]*1440,r.x[1],e[1]))
o=np.array(out)
w=1/o[:,2]**2;mu=(o[:,1]*w).sum()/w.sum()
print('weighted mean dt %.1f min; chi2 vs constant offset = %.1f for %d dof'%(mu,(((o[:,1]-mu)/o[:,2])**2).sum(),len(o)-1))
w=1/o[:,4]**2;mu=(o[:,3]*w).sum()/w.sum();print('depth scale chi2 = %.1f for %d dof'%((((o[:,3]-mu)/o[:,4])**2).sum(),len(o)-1))
np.save('look1.npy',o)
