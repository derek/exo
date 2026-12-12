#!/usr/bin/env python3
"""Noise-model run, step 2: cutoffs from the upside-down nulls (three rules), four-fold out-of-sample false alarms, grading.
    python s02_grade.py <new_raw_dir> <tts0307_raw_dir> <out_data_dir>
Methods: white_cat (TTS-0307's stored fit), red_cat (noise model, catalogue shape), red_own (noise model, own shape), scr (TTS-0307 screens).
Rules: star = per-star 99th percentile; pool = score / star's median null, pooled 99th percentile (PRIMARY); pls = pooled log location-and-spread."""
import glob, json, os, sys
import numpy as np, pandas as pd
SCR = ('s_timing', 's_duration', 's_extra_stack', 's_extra_single')
A_SCR = 1 - (1 - .01) ** (1 / 4.)
FITS = ('white_cat', 'red_cat', 'mask_cat')
RULES = ('pool', 'star', 'pls')
DEV = ['K00119.02', 'K00179.02', 'K00289.02', 'K00108.02', 'K03681.01', 'K03791.02', 'K01375.01', 'K02674.01']
MIN_NULL = 40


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


def fire(D, m, rule, train):
    """Boolean Series over D: does method m fire under `rule`, with cutoffs learned on the null rows `train` (index subset of D)?"""
    c = m + '_dchi2'
    T = D.loc[train]; T = T[T[c].notna()]
    n = T.groupby('kepoi')[c].size()
    okstars = set(n[n >= MIN_NULL * len(T.band.unique()) / 4.].index)
    val = D[c].where(D.kepoi.isin(okstars))
    if rule == 'star':
        cut = T.groupby('kepoi')[c].quantile(.99)
        return val > D.kepoi.map(cut), cut
    med = T.groupby('kepoi')[c].median()
    if rule == 'pool':
        z = val / D.kepoi.map(med)
    else:
        lt = np.log(T[c]); g = lt.groupby(T.kepoi)
        loc, spr = g.median(), (g.quantile(.84) - g.median())
        spr = spr.clip(lower=spr.median() / 2)
        z = (np.log(val) - D.kepoi.map(loc)) / D.kepoi.map(spr)
    zt = z.loc[T.index][T.kepoi.isin(okstars).values]
    cut = float(np.quantile(zt.dropna(), .99))
    return z > cut, cut


new, old, out = sys.argv[1], sys.argv[2], sys.argv[3]
new4 = sys.argv[4]          # re-run of the multi-planet stars with the neighbours masked
os.makedirs(out, exist_ok=True)
rows, stars = [], []
for fn in sorted(glob.glob(new + '/*.json')):
    r = json.load(open(fn)); df = pd.DataFrame(r['cases'])
    f4 = os.path.join(new4, r['kepoi'] + '.json')
    if os.path.exists(f4):
        r4 = json.load(open(f4)); d4 = pd.DataFrame(r4['cases'])
        assert len(d4) == len(df) and (d4.seed.values == df.seed.values).all() and (d4.arm.values == df.arm.values).all(), 'masked re-run draws differ: ' + r['kepoi']
        for c in ('dchi2', 'n', 'chi2dof'):
            df['mask_cat_' + c] = d4['mask_cat_' + c].values
        r['n_masked'] = r4['n_masked']; r['neighbours'] = r4['neighbours']
    else:
        for c in ('dchi2', 'n', 'chi2dof'):
            df['mask_cat_' + c] = df['red_cat_' + c].values       # nothing to mask: identical
    o = pd.DataFrame(json.load(open(os.path.join(old, r['kepoi'] + '.json')))['cases'])
    o = o[o.arm != 'BH'].rename(columns=dict(fit_dchi2='white_cat_dchi2', fit_n='white_cat_n'))
    assert len(df) == len(o) and (df.seed.values == o.seed.values).all() and (df.arm.values == o.arm.values).all(), 'draws differ from TTS-0307: ' + r['kepoi']
    for c in SCR + ('white_cat_dchi2',):
        df[c] = pd.to_numeric(o[c].values, errors='coerce')
    for m in FITS:
        df[m + '_dchi2'] = pd.to_numeric(df[m + '_dchi2'], errors='coerce')
    df['kepoi'] = r['kepoi']; df['cdpp6'] = r['cdpp6']; rows.append(df)
    stars.append(dict(kepoi=r['kepoi'], kepid=r['kepid'], cdpp6=r['cdpp6'], P=r['P'], rp_re=round(r['rp_re'], 2), mass_me=round(r['mass_me'], 1), n_transits=r['n_transits_in_span'],
                      dev_star=r['kepoi'] in DEV, white_ppm=round(1e6 * np.sqrt(r['red_own_noise']['white'])) if 'red_own_noise' in r else None,
                      slow_ppm=round(1e6 * r['red_own_noise']['slow_rms']) if 'red_own_noise' in r else None, multi=os.path.exists(f4), n_masked=r.get('n_masked', 0), key_sha=r['answer_key_sha256'][:12], seconds=r['seconds']))
D = pd.concat(rows, ignore_index=True)
D['null'] = D.arm.str.match(r'C\d'); D['band'] = D.arm.str[1:].where(D.null, '')
S = pd.DataFrame(stars).set_index('kepoi')
nullidx = D.index[D.null]
L = ['stars read %d; cases %d (A %d, nulls %d, moons %d)' % (len(S), len(D), (D.arm == 'A').sum(), D.null.sum(), (D.arm == 'B').sum())]

# ---- screens, TTS-0307's rule (per-star cutoffs), recomputed from the stored numbers
D['scr_meas'] = D[list(SCR)].notna().all(axis=1)
D['scr_fired'] = False
for k, g in D.groupby('kepoi'):
    nl = g[g.null]
    cs = {s: (float(np.quantile(nl[s].dropna(), 1 - A_SCR)) if nl[s].notna().sum() >= MIN_NULL else np.inf) for s in SCR}
    D.loc[g.index, 'scr_fired'] = pd.DataFrame({s: g[s].notna() & (g[s] > cs[s]) for s in SCR}).any(axis=1) & g.scr_meas

# ---- fits: full-sample cutoffs and four-fold out-of-sample false alarms
FA = []
for m in FITS:
    c = m + '_dchi2'
    N = D[D.null & D[c].notna()]
    S[m + '_null_med'] = N.groupby('kepoi')[c].median().round(1); S[m + '_null_n'] = N.groupby('kepoi')[c].size()
    S[m + '_A'] = D[D.arm == 'A'].set_index('kepoi')[c].round(1)
    if m + '_chi2dof' in D:
        S[m + '_chi2dof'] = N.groupby('kepoi')[m + '_chi2dof'].median().round(2)
    for rule in RULES:
        f, cut = fire(D, m, rule, nullidx)
        D['%s_%s' % (m, rule)] = f.fillna(False).astype(bool)
        S['%s_%s_Afired' % (m, rule)] = D[D.arm == 'A'].set_index('kepoi')['%s_%s' % (m, rule)]
        k = n = 0; per_star_k = pd.Series(0, index=S.index)
        for b in '0123':
            tr = D.index[D.null & (D.band != b)]; te = D.index[D.null & (D.band == b)]
            ff, _ = fire(D, m, rule, tr)
            ok = D.loc[te, c].notna() & D.loc[te, 'kepoi'].isin(S.index[S[m + '_null_n'] >= MIN_NULL])
            k += int(ff.loc[te][ok].sum()); n += int(ok.sum())
            per_star_k = per_star_k.add(D.loc[te][ok & ff.loc[te].fillna(False)].groupby('kepoi').size(), fill_value=0)
        lo, hi = wilson(k, n)
        FA.append(dict(method=m, rule=rule, false_alarms=k, n=n, pct=round(100 * k / n, 2), lo=round(100 * lo, 2), hi=round(100 * hi, 2), cut_all=(round(cut, 2) if np.isscalar(cut) else 'per star'),
                       worst_star_fa=int(per_star_k.max()), stars_with_fa=int((per_star_k > 0).sum())))
S['scr_A_meas'] = D[D.arm == 'A'].set_index('kepoi').scr_meas; S['scr_Afired'] = D[D.arm == 'A'].set_index('kepoi').scr_fired
FAd = pd.DataFrame(FA); FAd.to_csv(out + '/false_alarms.csv', index=False)
L += ['', 'OUT-OF-SAMPLE (four-fold) FALSE ALARMS ON UPSIDE-DOWN NULLS', FAd.to_string(index=False)]
L += ['', 'MOON-FREE SCORE (median over stars of the per-star median upside-down chi-squared gain; quartiles):']
for m in FITS:
    v = S[m + '_null_med'].dropna(); L.append('  %-9s %.1f (%.1f-%.1f)' % (m, v.median(), v.quantile(.25), v.quantile(.75)))
for m in ('red_cat', 'mask_cat'):
    v = S[m + '_chi2dof']; L.append('  %s planet-only chi-squared per point: median %.2f, stars within 0.85-1.25: %d of %d; outside: %s' % (m, v.median(), v.between(.85, 1.25).sum(), v.notna().sum(), ', '.join('%s %.2f' % (k, x) for k, x in v[~v.between(.85, 1.25)].dropna().items())))
L += ['', 'ARM A (real star, nothing planted): stars that fire (confounded)']
for rule in RULES:
    for m in FITS:
        col = '%s_%s_Afired' % (m, rule); L.append('  %-5s %-9s %2d of %d measured: %s' % (rule, m, S[col].sum(), (S[m + '_null_n'] >= MIN_NULL).sum(), ', '.join(S.index[S[col]])))
L.append('  screens (TTS-0307 rule) %d of %d measured: %s' % (S.scr_Afired.sum(), S.scr_A_meas.sum(), ', '.join(S.index[S.scr_Afired])))
S.reset_index().to_csv(out + '/per_star.csv', index=False)

# ---- recovery
B = D[D.arm == 'B'].copy()
tab = []
def table(pool_name, starset, methods, rule):
    g0 = B[B.kepoi.isin(starset)]
    for sep in (.1, .25, .4):
        for meth, col in methods:
            g = g0[g0.sep_bin == sep]; rad, rec, first = [], [], len(tab)
            for rd in sorted(g.moon_re.unique()):
                x = g[g.moon_re == rd]; n = len(x); k = int(col(x).sum()); lo, hi = wilson(k, n)
                tab.append(dict(rule=rule, pool=pool_name, sep_hill=sep, method=meth, moon_re=rd, n=n, fired=k, frac=round(k / n, 3), lo=round(lo, 3), hi=round(hi, 3), n_stars=x.kepoi.nunique()))
                rad.append(rd); rec.append(k / n)
            for t in tab[first:]: t['r50'] = crossing(rad, rec, .5); t['r90'] = crossing(rad, rec, .9)
for rule in RULES:
    ok = {m: set(S.index[(S[m + '_null_n'] >= MIN_NULL) & ~S['%s_%s_Afired' % (m, rule)].astype(bool) & S[m + '_A'].notna()]) for m in FITS}
    okscr = set(S.index[S.scr_A_meas & ~S.scr_Afired])
    paired = ok['white_cat'] & ok['mask_cat'] & okscr
    paired_fits = ok['white_cat'] & ok['mask_cat'] & ok['red_cat']
    meths = [(m, (lambda x, m=m: x['%s_%s' % (m, rule)])) for m in FITS] + [('scr', lambda x: x.scr_fired), ('mask_cat or scr', lambda x: x['mask_cat_%s' % rule] | x.scr_fired)]
    table('paired: clean for old fit, new fit and screens', paired, meths, rule)
    table('paired, without the 8 development stars', paired - set(DEV), meths, rule)
    table('fits only: clean for all three fits', paired_fits, meths[:3], rule)
    multi = set(S.index[S.multi])
    table('17 multi-planet stars only: paired', paired & multi, meths, rule)
    table('30 single-planet stars only: paired', paired - multi, meths, rule)
    for m in FITS:
        table('own clean stars', ok[m], [meths[FITS.index(m)]], rule)
    if rule == 'pool':
        L += ['', 'STAR SETS (rule pool): paired %d, paired without development stars %d, clean for all three fits %d, own clean: %s' % (len(paired), len(paired - set(DEV)), len(paired_fits), {m: len(ok[m]) for m in FITS})]
        g = B[B.kepoi.isin(paired) & (B.sep_bin == .25) & B.moon_re.between(1.0, 2.0)]
        a, b = g['mask_cat_pool'], g['white_cat_pool']
        L.append('paired cases 1-2 Earth radii at 0.25 Hill: caught by new only %d, by old only %d, both %d, neither %d' % ((a & ~b).sum(), (~a & b).sum(), (a & b).sum(), (~a & ~b).sum()))
        g = B[B.kepoi.isin(paired)].copy(); g['qb'] = pd.cut(g.q, [0, .003, .01, .03, .1], labels=['<0.3%', '0.3-1%', '1-3%', '3-10%'])
        for bb, x in g.groupby('qb', observed=True):
            L.append('  mass ratio %-7s n %5d  old fit %5.1f%%  new fit %5.1f%%  screens %5.1f%%  new or screens %5.1f%%' % (bb, len(x), 100 * x.white_cat_pool.mean(), 100 * x.mask_cat_pool.mean(), 100 * x.scr_fired.mean(), 100 * (x.mask_cat_pool | x.scr_fired).mean()))
T = pd.DataFrame(tab); T.to_csv(out + '/recovery.csv', index=False)
thr = T.drop_duplicates(['rule', 'pool', 'sep_hill', 'method'])[['rule', 'pool', 'sep_hill', 'method', 'r50', 'r90', 'n_stars']]
thr.to_csv(out + '/thresholds.csv', index=False)
L += ['', 'SIZE CAUGHT HALF THE TIME (r50) AND 90% (r90), Earth radii', thr.to_string(index=False)]
for rule in RULES:
    for pool in ('paired: clean for old fit, new fit and screens', 'paired, without the 8 development stars'):
        x = T[(T.rule == rule) & (T.pool == pool) & (T.sep_hill == .25)]
        if len(x):
            L += ['', 'rule %s, %s, 0.25 Hill: fraction caught (n cases, stars)' % (rule, pool)]
            L.append(x.pivot(index='moon_re', columns='method', values='frac').join(x[x.method == 'mask_cat'].set_index('moon_re')[['n', 'n_stars', 'lo', 'hi']].rename(columns=dict(lo='mask_cat_lo', hi='mask_cat_hi'))).to_string())
D.drop(columns=[c for c in D.columns if c.endswith(('_k', '_b', '_refit_ok'))]).to_csv(out + '/graded_cases.csv.gz', index=False)
open(out + '/SUMMARY.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
