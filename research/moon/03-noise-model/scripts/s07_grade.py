#!/usr/bin/env python3
"""Part 5 grading. Part-4 arms A and B (data4/graded_cases.csv.gz, mask_cat score) graded against three nulls:
C = upside-down copies (part 4), R1 = individual-fit real-star null (primary), R2 = copied-window real-star null.
    python s07_grade.py <data4_dir> <raw_R_dir> <out_dir>
Cutoff rule = part 4's pooled rule (score / star's median null score, 99th percentile over stars with >= 40 nulls), four-fold out-of-sample false alarms by offset band."""
import glob, json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
MIN_NULL = 40
d4, rawdir, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)


def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)


def crossing(x, rec, level):
    if rec[0] >= level: return '<%g' % x[0]
    for j in range(1, len(x)):
        if rec[j] >= level:
            return '%.2f' % (x[j-1] + (level - rec[j-1]) / (rec[j] - rec[j-1]) * (x[j] - x[j-1]))
    return '>%g' % x[-1]


def pool_fire(D, train):
    c = 'mask_cat_dchi2'
    T = D.loc[train]; T = T[T[c].notna()]
    n = T.groupby('kepoi')[c].size()
    ok = set(n[n >= MIN_NULL].index)
    med = T.groupby('kepoi')[c].median()
    z = D[c].where(D.kepoi.isin(ok)) / D.kepoi.map(med)
    cut = float(np.quantile(z.loc[T.index][T.kepoi.isin(ok).values].dropna(), .99))
    return z > cut, cut, ok, med


old = pd.read_csv(os.path.join(d4, 'graded_cases.csv.gz'))
base = old[~old.arm.str.match(r'C\d')][['kepoi', 'arm', 'moon_re', 'sep_bin', 'q', 'mask_cat_dchi2', 'mask_cat_chi2dof']].copy()
base['null'] = False; base['band'] = ''
Cn = old[old.arm.str.match(r'C\d')][['kepoi', 'arm', 'mask_cat_dchi2', 'mask_cat_chi2dof']].copy(); Cn['null'] = True; Cn['band'] = Cn.arm.str[1:]
rows = []
for fn in sorted(glob.glob(rawdir + '/*.json')):
    r = json.load(open(fn)); df = pd.DataFrame(r['cases']); df['kepoi'] = r['kepoi']; rows.append(df)
R = pd.concat(rows, ignore_index=True)
R['mask_cat_dchi2'] = pd.to_numeric(R.dchi2, errors='coerce'); R['mask_cat_chi2dof'] = R.get('chi2dof'); R['null'] = True; R['band'] = R.band.astype(str)
stars = sorted(R.kepoi.unique())
L = ['stars with real-star nulls: %d; null cases R1 %d, R2 %d' % (len(stars), (R.build == 'R1').sum(), (R.build == 'R2').sum())]
src = {'C': Cn[Cn.kepoi.isin(stars)]}
for b in ('R1', 'R2'):
    src[b] = R[R.build == b][['kepoi', 'arm', 'mask_cat_dchi2', 'mask_cat_chi2dof', 'null', 'band']]
res = {}; FA = []
RAD = sorted(base.moon_re.dropna().unique())
for name, N in src.items():
    D = pd.concat([base[base.kepoi.isin(stars)], N], ignore_index=True)
    ni = D.index[D.null]
    f, cut, ok, med = pool_fire(D, ni)
    D['fired'] = f.fillna(False)
    k = n = 0; perk = pd.Series(0, index=stars, dtype=float)
    for b in '0123':
        tr = D.index[D.null & (D.band != b)]; te = D.index[D.null & (D.band == b)]
        ff, _, ok2, _ = pool_fire(D, tr)
        m = D.loc[te, 'mask_cat_dchi2'].notna() & D.loc[te, 'kepoi'].isin(ok2)
        hit = ff.loc[te].fillna(False) & m
        k += int(hit.sum()); n += int(m.sum()); perk = perk.add(D.loc[te][hit].groupby('kepoi').size(), fill_value=0)
    lo, hi = wilson(k, n); top5 = perk.sort_values(ascending=False).head(5).sum()
    A = D[(D.arm == 'A')].set_index('kepoi')
    measured = [s for s in stars if s in ok and pd.notna(A.mask_cat_dchi2.get(s))]
    afire = [s for s in measured if A.fired[s]]
    zA = (A.mask_cat_dchi2 / med).round(1)
    L += ['', '== null source %s ==' % name,
          'pooled cutoff %.2f x star typical score; typical null score median %.1f; out-of-sample false alarms %d of %d = %.2f%% (%.2f-%.2f); five worst stars hold %d of %d' % (cut, med.median(), k, n, 100 * k / n, 100 * lo, 100 * hi, top5, k),
          'arm A (real star, nothing planted) fires on %d of %d measured: %s' % (len(afire), len(measured), ', '.join(afire))]
    FA.append(dict(source=name, cutoff=cut, fa=k, n=n, pct=100 * k / n, lo=100 * lo, hi=100 * hi, top5=int(top5), A_fired=len(afire), A_measured=len(measured), null_med=float(med.median())))
    res[name] = dict(D=D, ok=ok, afire=set(afire), measured=set(measured), cut=cut, med=med, zA=zA)
pd.DataFrame(FA).to_csv(out + '/false_alarms.csv', index=False)
pd.DataFrame({k: v['zA'] for k, v in res.items()}).to_csv(out + '/arm_A_scores_over_typical.csv')

# ---- catch rates: planted moons (arm B), stars clean under BOTH the part-4 cutoff and the real-star cutoff
def table(stars_set, label, sep=.25):
    out_rows = []
    for name in src:
        B = res[name]['D']; B = B[(B.arm == 'B') & B.kepoi.isin(stars_set)]
        for rad in RAD:
            g = B[(B.moon_re == rad) & (B.sep_bin == sep)]
            g = g[g.mask_cat_dchi2.notna()]
            if len(g):
                out_rows.append(dict(pool=label, source=name, sep=sep, moon_re=rad, n=len(g), caught=int(g.fired.sum()), frac=g.fired.mean()))
    T = pd.DataFrame(out_rows)
    return T
tabs = []
for b in ('R1', 'R2'):
    paired = (res['C']['ok'] & res[b]['ok'] & res['C']['measured'] & res[b]['measured']) - res['C']['afire'] - res[b]['afire']
    cleanR = (res[b]['ok'] & res[b]['measured']) - res[b]['afire']
    L += ['', '== catch rates, %s: stars clean for both cutoffs (%d), 0.25 Hill; then all stars clean for %s alone (%d) ==' % (b, len(paired), b, len(cleanR))]
    for lab, S in (('paired C and ' + b, paired), ('clean for ' + b, cleanR)):
        T = table(S, lab)
        T['pool_src'] = b
        tabs.append(T)
        for name in ('C', b):
            t = T[T.source == name]
            if not len(t): continue
            rad = list(t.moon_re); rec = list(t.frac)
            L.append('  %s, %d stars, cutoff from %s: r50 %s, r90 %s Re; ' % (lab, len(S), name, crossing(rad, rec, .5), crossing(rad, rec, .9)) +
                     ' '.join('%.2g Re %.0f%% (%d/%d)' % (r, 100 * f, c, n) for r, f, c, n in zip(t.moon_re, t.frac, t.caught, t.n)))
        # invisible moons (0.5-0.75 Re) over all separations
        for name in ('C', b):
            B = res[name]['D']; B = B[(B.arm == 'B') & B.kepoi.isin(S) & B.moon_re.isin([0.5, 0.75]) & B.mask_cat_dchi2.notna()]
            if len(B):
                lo, hi = wilson(int(B.fired.sum()), len(B))
                L.append('  moons of 0.5-0.75 Re, all separations, cutoff from %s: %d of %d = %.2f%% (%.2f-%.2f)' % (name, B.fired.sum(), len(B), 100 * B.fired.mean(), 100 * lo, 100 * hi))
pd.concat(tabs).to_csv(out + '/recovery.csv', index=False)
open(out + '/SUMMARY.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
