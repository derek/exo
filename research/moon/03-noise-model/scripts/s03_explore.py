#!/usr/bin/env python3
"""EXPLORATORY, decided after seeing the graded results (so: a lead, not a result). The pooled-ratio rule applied to the
stars with no other known transiting planet (koi_count == 1), where no neighbour planet's dips can fall in a null window.
    python s03_explore.py <data_dir> <koi_inputs.csv>"""
import sys, numpy as np, pandas as pd
d, inp = sys.argv[1], sys.argv[2]
D = pd.read_csv(d + '/graded_cases.csv.gz'); K = pd.read_csv(inp).set_index('kepoi_name')
S = pd.read_csv(d + '/per_star.csv').set_index('kepoi')
def wilson(k, n, z=1.96):
    p = k / n; dd = 1 + z * z / n; c = (p + z * z / (2 * n)) / dd; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / dd
    return max(0, c - h), min(1, c + h)
def crossing(x, rec, level=.5):
    if rec[0] >= level: return '<%g' % x[0]
    for j in range(1, len(x)):
        if rec[j] >= level: return '%.2f' % (x[j-1] + (level - rec[j-1]) / (rec[j] - rec[j-1]) * (x[j] - x[j-1]))
    return '>%g' % x[-1]
L = []
for label, stars in (('single-planet stars (koi_count = 1)', set(K.index[K.koi_count == 1])), ('multi-planet stars', set(K.index[K.koi_count > 1])), ('all 47', set(K.index))):
    X = D[D.kepoi.isin(stars)]
    L.append('\n== %s: %d stars' % (label, X.kepoi.nunique()))
    fired, clean = {}, {}
    for m in ('white_cat', 'red_cat', 'red_own'):
        c = m + '_dchi2'; N = X[X.null & X[c].notna()]
        ok = N.groupby('kepoi')[c].size(); ok = set(ok[ok >= 40].index)
        k = n = 0
        for b in range(4):
            tr, te = N[(N.band != b) & N.kepoi.isin(ok)], N[(N.band == b) & N.kepoi.isin(ok)]
            med = tr.groupby('kepoi')[c].median(); cut = np.quantile(tr[c] / tr.kepoi.map(med), .99)
            k += int((te[c] / te.kepoi.map(med) > cut).sum()); n += len(te)
        Nk = N[N.kepoi.isin(ok)]; med = Nk.groupby('kepoi')[c].median(); cut = float(np.quantile(Nk[c] / Nk.kepoi.map(med), .99))
        z = X[c] / X.kepoi.map(med); fired[m] = z > cut
        A = X[X.arm == 'A']; clean[m] = set(A.kepoi[~fired[m][A.index] & A[c].notna() & A.kepoi.isin(ok)])
        lo, hi = wilson(k, n)
        L.append('%-9s cutoff %.2f x the star\'s typical moon-free score; out-of-sample false alarms %d of %d = %.2f%% (%.1f-%.1f%%); arm A fires on %d of %d' % (m, cut, k, n, 100 * k / n, 100 * lo, 100 * hi, len(ok) - len(clean[m]), len(ok)))
    both = clean['white_cat'] & clean['red_own'] & clean['red_cat']
    B = X[(X.arm == 'B') & X.kepoi.isin(both)]
    for sep in (.1, .25, .4):
        g = B[B.sep_bin == sep]; rads = sorted(g.moon_re.unique()); row = {}
        for m in ('white_cat', 'red_cat', 'red_own'):
            rec = [fired[m][g.index[g.moon_re == r]].mean() for r in rads]; row[m] = (crossing(rads, rec), rec)
        L.append('  %.2f Hill, %d stars clean for all three fits: half caught at old %s, noise model + catalogue shape %s, noise model + own shape %s Earth radii' % (sep, len(both), row['white_cat'][0], row['red_cat'][0], row['red_own'][0]))
        if sep == .25:
            for i, r in enumerate(rads):
                n = int((g.moon_re == r).sum()); kk = int(round(row['red_own'][1][i] * n)); lo, hi = wilson(kk, n)
                L.append('     %.2f Re: old %4.1f%%  red_cat %4.1f%%  red_own %4.1f%% (%d of %d, %.0f-%.0f%%)  stars %d' % (r, 100 * row['white_cat'][1][i], 100 * row['red_cat'][1][i], 100 * row['red_own'][1][i], kk, n, 100 * lo, 100 * hi, g[g.moon_re == r].kepoi.nunique()))
            gg = g[g.moon_re.between(1, 2)]; a, b = fired['red_own'][gg.index], fired['white_cat'][gg.index]
            L.append('     1-2 Re cases: caught by new only %d, old only %d, both %d, neither %d' % ((a & ~b).sum(), (~a & b).sum(), (a & b).sum(), (~a & ~b).sum()))
open(d + '/EXPLORATORY_single_planet_stars.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
