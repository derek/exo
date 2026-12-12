exec(open('look1.py').read().split("print('transit-by-transit")[0])
from scipy.optimize import least_squares
rng=np.random.default_rng(5)
def fitone(t,f,x,bad):
    m=np.abs(t-x)<=W
    tt,ff,bm=t[m]-x,f[m],bad[m]
    oot=np.abs(tt)>0.75*g['dur_d']+.05
    if (~oot&~bm).sum()<30 or m.sum()<100: return None
    sig=np.std(ff[oot&~bm])
    def res(p):
        dt,ks,s,b0,b1=p
        return ((b0+b1*tt/W)*moons._body(tt,dt,P/s,g['k']*ks,g['a_rs'],base.b,base.u)-ff)/sig
    best=None
    for dt0 in (-.04,-.02,0,.02,.04):
        r=least_squares(res,[dt0,1,1,np.median(ff),0],bounds=([-.15,.3,.5,.9,-.01],[.15,3,2,1.1,.01]),x_scale=[.02,.2,.2,1e-3,1e-3])
        if best is None or r.cost<best.cost:best=r
    return best.x
# real transits (good ones)
real=[]
for x in real_tc:
    r=fitone(t,f,x,bad)
    if r is not None: real.append((x,)+tuple(r[:3]))
real=np.array(real);print('real dt(min):',np.round(real[:,1]*1440,1),'  sd=%.1f'%(real[:,1]*1440).std(ddof=1),' depth scale sd=%.4f dur scale sd=%.4f'%(real[:,2].std(ddof=1),real[:,3].std(ddof=1)))
# injected: place the catalogue transit (fixed epoch, dt=0) at random times away from real & neighbour transits, in the real curve
sds=[];dsd=[];allres=[]
for trial in range(60):
    off=rng.uniform(.2,.8)*P
    xs=real_tc+off
    f2=f*np.ones(len(t))
    for x in xs:
        s=np.abs(t-x)<W
        if s.any(): f2[s]*=moons._body(t[s]-x,0.,P,g['k'],g['a_rs'],base.b,base.u)
    rr=[fitone(t,f2,x,bad) for x in xs]
    rr=np.array([r for r in rr if r is not None])
    if len(rr)>=4: sds.append((rr[:,0]*1440).std(ddof=1));dsd.append(rr[:,1].std(ddof=1)); allres+=list(rr[:,0]*1440)
sds=np.array(sds)
print('injected perfect planet, same fit: sd of timing across transits: median %.1f min, 95th pct %.1f, max %.1f (n=%d trials); pooled sd %.1f'%(np.median(sds),np.percentile(sds,95),sds.max(),len(sds),np.std(allres)))
print('depth-scale sd median %.4f'%np.median(dsd))
print('fraction of injected trials with sd >= real (%.1f): %.3f'%((real[:,1]*1440).std(ddof=1),(sds>=(real[:,1]*1440).std(ddof=1)).mean()))
