exec(open('look3.py').read().split("print({k")[0])
orig=mf._grid
for lim in (2.06,1.346,1.088,0.88,0.711):
    mf._grid=lambda p,lim=lim:[(a,t_) for a,t_ in orig(p) if a<=lim+1e-9]
    r=mf.fit(p); print('a_m<=%.2f R* (%.2f of rule Hill): dchi2 %.1f  q %.3f  moon %.2f Re  a_m %.2f t_m %.0f'%(lim,lim/p['r_hill'],r['dchi2'],r['q'],r['moon_re'],r['a_m'],r['t_m']))
