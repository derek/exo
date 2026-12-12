#!/usr/bin/env python3
"""STORM 58 check, step 2: which star dips at the published times? Reads out/seg*.npz (photometry per segment).
    python search.py <out_dir> [minflux]
Per star: normalise by its median, divide by the median of the 150 brightest clean stars (removes shared jitter),
then a box matched filter at the paper's moon i (centre 60942.4762, 1.42 h) and moon ii (60942.5829, 2.13 h) times, with a local baseline either side."""
import sys, glob, numpy as np
d = sys.argv[1]; minflux = float(sys.argv[2]) if len(sys.argv) > 2 else 20.
S = np.load(d + '/sources.npz'); 
segs = sorted(glob.glob(d + '/seg*.npz'))
T, F, G = [], [], []
for fn in segs:
    P = np.load(fn); T.append(P['bjd']); F.append(P['flux']); G.append(P['flag'])
t = np.concatenate(T); f = np.vstack(F); g = np.vstack(G)
o = np.argsort(t); t, f, g = t[o], f[o], g[o]
print('segments', len(segs), 'integrations', len(t), 'span %.4f-%.4f' % (t.min(), t.max()))
f = np.where(g, np.nan, f)
good = (~S['sat']) & (np.nanmedian(f, axis=0) > minflux) & (np.isnan(f).mean(axis=0) < 0.2)
print('usable stars', good.sum(), 'of', len(good))
fn_ = f / np.nanmedian(f, axis=0)
# ensemble: brightest 150 clean stars
bright = np.argsort(-np.where(good, np.nanmedian(f, axis=0), -1))[:150]
ens = np.nanmedian(fn_[:, bright], axis=1)
r = fn_ / ens[:, None]
DIPS = dict(moon_i=(60942.4762, 1.42 / 24), moon_ii=(60942.5829, 2.13 / 24), moon_iii=(60944.337, 2.97 / 24))
res = []
for name, (c, D) in DIPS.items():
    inn = np.abs(t - c) < D / 2
    bl = (np.abs(t - c) >= D / 2) & (np.abs(t - c) < D / 2 + 0.05)
    left = bl & (t < c); right = bl & (t > c)
    print(name, 'in-window integrations', inn.sum(), 'baseline left', left.sum(), 'right', right.sum())
    if inn.sum() < 5 or left.sum() < 5 or right.sum() < 5:
        continue
    for s in np.nonzero(good)[0]:
        a, b0 = r[inn, s], r[bl, s]
        a, b0 = a[np.isfinite(a)], b0[np.isfinite(b0)]
        if len(a) < 5 or len(b0) < 10: continue
        sig = 1.4826 * np.median(np.abs(b0 - np.median(b0)))
        depth = np.median(b0) - np.mean(a)
        snr = depth / (sig / np.sqrt(len(a)))
        res.append((name, int(s), int(S['x'][s]), int(S['y'][s]), float(np.nanmedian(f[:, s])), depth, sig, snr))
import json
json.dump(res, open(d + '/search_res.json', 'w'))
for name in DIPS:
    rr = sorted([x for x in res if x[0] == name], key=lambda x: -x[7])[:8]
    print('\n', name, 'top dippers:  star idx, x, y, flux, depth, per-int scatter, SNR')
    for x in rr: print('  %4d %5d %5d %8.1f depth %.4f scatter %.4f snr %.1f' % x[1:])
# stars dipping at both moon i and ii
a = {x[1]: x for x in res if x[0] == 'moon_i'}; b = {x[1]: x for x in res if x[0] == 'moon_ii'}
both = sorted([(min(a[s][7], b[s][7]), s) for s in a if s in b], reverse=True)[:8]
print('\nBoth dips (min SNR):', [(round(v, 1), s, int(S['x'][s]), int(S['y'][s])) for v, s in both])
print('number of stars scored per dip', {n: sum(1 for x in res if x[0] == n) for n in DIPS})
