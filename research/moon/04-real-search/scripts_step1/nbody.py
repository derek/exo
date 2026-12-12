import rebound,numpy as np
Ms=1.09; Me=3.003e-6
Pb,Tb=15.96532718,142.178033; Pc,Tc=179.609803,295.330361
def sim_tt(mb,mc,eb=0.,ec=0.,incr=0.,omega_c=0.):
    s=rebound.Simulation();s.units=('day','AU','Msun');s.integrator='ias15'
    s.add(m=Ms)
    s.add(m=mb*Me,P=Pb,e=eb,omega=0,M=0)   # placeholder phases; fix by transit time below
    s.add(m=mc*Me,P=Pc,e=ec,omega=omega_c,M=0)
    s.move_to_com()
    # phase the planets so first transit times match: set true anomaly such that planet at transit at t=0 offset; transit when planet at x>0? use observer along +z... simply scan
    return s
def tts(mb,mc,ec=0.,omc=0.,t0=-100.,tend=1700.):
    # observer along +x: transit when planet y~0 and x>0? use sky-plane: observer on +z? Use: transit when x crosses 0 with y<0 side facing observer at +y
    out={1:[],2:[]}
    # set so planet b transits at Tb, c at Tc (epoch t=0 -> BKJD 0). Use circular phasing: true longitude at time 0
    s=rebound.Simulation();s.units=('day','AU','Msun');s.integrator='ias15';s.add(m=Ms)
    # observer along +y direction ... transit when planet has theta=pi/2 (along +y, between star & observer): theta=2pi*(t-T)/P + pi/2 at epoch
    for (m,P,T,e,om) in ((mb,Pb,Tb,0.,0.),(mc,Pc,Tc,ec,omc)):
        # time from T back to t=t0  -> mean longitude at t0
        lam=np.pi/2-2*np.pi*(T-t0)/P
        s.add(m=m*Me,P=P,e=e,omega=om,l=lam)
    s.move_to_com();s.t=t0
    ps=s.particles
    ts=np.arange(t0,tend,0.02)
    prev=None
    for t in ts:
        s.integrate(t,exact_finish_time=1)
        for i in (1,2):
            p=ps[i]; x=p.x-ps[0].x; y=p.y-ps[0].y
            if prev is not None:
                px=prev[i]
                if px*x<0 and y>0:   # crossing x=0 with planet toward observer(+y)
                    out[i].append(t - 0.02*abs(x)/(abs(x)+abs(px)))
        prev={i:ps[i].x-ps[0].x for i in (1,2)}
    return {k:np.array(v) for k,v in out.items()}
if __name__=='__main__':
    import sys
    for mb,mc in ((9.7,58.5),(9.7,20),(20,58.5)):
        o=tts(mb,mc)
        c=o[2]; n=np.round((c-Tc)/Pc); A=np.polyfit(n,c,1); r=(c-np.polyval(A,n))*1440
        print(mb,mc,'c transits',len(c),'TTV min:',np.round(r,1), 'fit P %.4f'%A[0])
