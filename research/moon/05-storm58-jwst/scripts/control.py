import sys, glob, numpy as np, json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d = '/tmp/jw/out'; S = np.load(d + '/sources.npz')
T, F, G = [], [], []
for fn in sorted(glob.glob(d + '/seg*.npz')):
    P = np.load(fn); T.append(P['bjd']); F.append(P['flux']); G.append(P['flag'])
t = np.concatenate(T); f = np.vstack(F); g = np.vstack(G); o = np.argsort(t); t, f, g = t[o], f[o], g[o]
f = np.where(g, np.nan, f)
good = (~S['sat']) & (np.nanmedian(f, axis=0) > 20) & (np.isnan(f).mean(axis=0) < 0.2)
fn_ = f / np.nanmedian(f, axis=0)
bright = np.argsort(-np.where(good, np.nanmedian(f, axis=0), -1))[:150]
r = fn_ / np.nanmedian(fn_[:, bright], axis=1)[:, None]
print('span %.4f-%.4f, %d integrations, %d usable stars' % (t.min(), t.max(), len(t), good.sum()))
def snr_at(c, D, idx):
    inn = np.abs(t - c) < D / 2; bl = (np.abs(t - c) >= D / 2) & (np.abs(t - c) < D / 2 + 0.05)
    if inn.sum() < 0.8 * D / np.median(np.diff(t)) or (bl & (t < c)).sum() < 8 or (bl & (t > c)).sum() < 8: return None
    a = r[inn][:, idx]; b = r[bl][:, idx]
    sig = 1.4826 * np.nanmedian(np.abs(b - np.nanmedian(b, axis=0)), axis=0)
    dep = np.nanmedian(b, axis=0) - np.nanmean(a, axis=0)
    return dep / (sig / np.sqrt(np.sum(np.isfinite(a), axis=0)))
idx = np.nonzero(good)[0]
for name, c, D in (('moon_i', 60942.4762, 1.42 / 24), ('moon_ii', 60942.5829, 2.13 / 24)):
    s0 = snr_at(c, D, idx)
    top = np.argsort(-s0)[:5]
    print('\n', name, 'published time: top stars', [(int(idx[k]), int(S['x'][idx[k]]), int(S['y'][idx[k]]), round(float(s0[k]), 1)) for k in top])
    # control: every other centre in the span, same duration; how often does ANY star reach the top SNR / how many stars exceed 10
    cs = np.arange(t.min() + 0.05, t.max() - 0.05, 0.004); mx, n10, who = [], [], []
    for cc in cs:
        if abs(cc - c) < D + 0.02: continue
        s = snr_at(cc, D, idx)
        if s is None: continue
        mx.append(np.nanmax(s)); n10.append(int((s > 10).sum())); who.append(int(idx[np.nanargmax(s)]))
    mx = np.array(mx); print(' control centres %d: best-star SNR median %.1f, 95th pct %.1f, max %.1f; stars above 10: median %d, max %d' % (len(mx), np.median(mx), np.percentile(mx, 95), mx.max(), np.median(n10), max(n10)))
    print(' at the published time: best-star SNR %.1f, stars above 10: %d' % (np.nanmax(s0), (s0 > 10).sum()))
fig, ax = plt.subplots(4, 1, figsize=(10, 11), sharex=True)
for a, s in zip(ax, (350, 345, 796, 1268)):
    a.plot(t, r[:, s], '.', ms=3); a.set_title('star %d at (%d, %d), flux %.0f' % (s, S['x'][s], S['y'][s], np.nanmedian(f[:, s])), fontsize=9)
    for c, D in ((60942.4762, 1.42 / 24), (60942.5829, 2.13 / 24)): a.axvspan(c - D / 2, c + D / 2, color='r', alpha=.15)
plt.tight_layout(); plt.savefig('/tmp/jw/out/candidates.png', dpi=90)
