exec(open('look1.py').read().split("print('transit-by-transit")[0])
tcg=real_tc
p=mf3.prepare(t,f,tcg,base,mask_tc=real_tc,noise='red',template='catalogue',bad=bad)
ft=mf.fit(p)
print({k:(v if not hasattr(v,'__len__') or len(str(v))<200 else '...') for k,v in ft.items()})
print('host',base.host,moons.HOSTS[base.host])
g2=list(mf._grid(p))
am=sorted(set(round(a,3) for a,_ in g2));print('a_m grid',am)
for a,tms in g2:
    if abs(a-ft['a_m'])<1e-6: print('t_m grid for best a_m',np.round(tms,1))
print('r_hill',p['r_hill'],'r_star',p['r_star'],'v_p',p['v_p'],'mp',p['mp'])
