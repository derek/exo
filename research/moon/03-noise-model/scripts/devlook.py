import json, glob, sys, numpy as np, pandas as pd
pd.set_option('display.width', 250)
d = sys.argv[1]; V = sys.argv[2].split(',')
rows = []
for fn in sorted(glob.glob(d + '/*.json')):
    r = json.load(open(fn)); df = pd.DataFrame(r['cases']); df['kepoi'] = r['kepoi']; rows.append(df)
    if 'red_own_noise' in r: print(r['kepoi'], 'white sd ppm %.0f' % (1e6*np.sqrt(r['red_own_noise']['white'])), 'slow rms ppm %.0f' % (1e6*r['red_own_noise']['slow_rms']), 'hp d %.1f' % r['red_own_noise']['hp_days'])
D = pd.concat(rows); D['null'] = D.arm.str.match(r'C\d')
for v in V:
    c = v + '_dchi2'
    print('\n==', v)
    N = D[D.null & D[c].notna()]
    med = N.groupby('kepoi')[c].median()
    print(pd.DataFrame(dict(n=N.groupby('kepoi')[c].size(), med=med, q90=N.groupby('kepoi')[c].quantile(.9), mx=N.groupby('kepoi')[c].max(), A=D[D.arm=='A'].set_index('kepoi')[c],
          chi2dof=(N.groupby('kepoi')[v + '_chi2dof'].median() if v + '_chi2dof' in N else np.nan))).round(2).to_string())
    z = D[c] / D.kepoi.map(med)
    cut = np.quantile(z[D.null & z.notna()], .99)
    print('pooled cut (x star median): %.2f ; spread of log z among nulls: %.3f' % (cut, np.log(z[D.null & z.notna()]).std()))
    B = D[(D.arm == 'B') & z.notna()].copy(); B['hit'] = z[B.index.values if False else (D.arm == 'B') & z.notna()] > cut
    print(B.groupby('moon_re').hit.agg(['mean', 'size']).T.round(2).to_string())
    print('by sep', B[B.moon_re.between(1, 2)].groupby('sep_bin').hit.mean().round(2).to_dict(), ' all B %.3f' % B.hit.mean(), 'A fired:', list(D[(D.arm=='A') & (z > cut)].kepoi))
