import sys, numpy as np, pandas as pd
sys.path.insert(0,'/home/user/transit-trials/searches/TTS-0307/scripts'); sys.path.insert(0,'/tmp/nm/scripts')
import moonfit2 as m2
from scipy.optimize import nnls
rows = {r.kepoi_name: r for r in pd.read_csv('/home/user/transit-trials/searches/TTS-0306/data/koi_inputs.csv').itertuples()}
for n in sys.argv[2:]:
    D = np.load('/tmp/nm/lc/%s.npz' % n); t, f = D['t'], D['f']; r = rows[n]
    cad = np.median(np.diff(t)); P = r.koi_period; t0 = r.koi_time0bk - 2167
    tc = t0 + P * np.arange(-2, 20)
    # raw acf as in noise_model
    keep = np.ones(len(t), bool)
    for x in tc: keep &= np.abs(t - x) > 3
    idx = np.round((t[keep] - t[0]) / cad).astype(int); x = np.full(idx.max() + 1, np.nan); x[idx] = f[keep]
    w = int(round(float(sys.argv[1]) / cad)) | 1
    med = pd.Series(x).rolling(w, center=True, min_periods=w // 3).median().to_numpy(); rr = x / med - 1
    sd = 1.4826 * np.nanmedian(np.abs(rr - np.nanmedian(rr))); nclip = int((np.abs(rr) > 5 * sd).sum()); rr[np.abs(rr) > 5 * sd] = np.nan
    ok = np.isfinite(rr); z = np.where(ok, rr, 0); m = ok * 1.
    L = 300
    acf = np.array([(z[:len(z) - k] * z[k:]).sum() / max(1, (m[:len(z) - k] * m[k:]).sum()) for k in range(L)])
    nm = m2.noise_model(t, f, cad, tc, 3.0, hp_days=float(sys.argv[1]))
    mod = m2.cov_of_lags(nm, np.arange(L))
    print(n, 'kepmag', r.koi_kepmag, 'teff', r.koi_steff, 'clipped', nclip, 'sd ppm', round(sd * 1e6))
    print(' lag   ', [0, 1, 2, 3, 5, 8, 12, 20, 30, 50, 80, 120, 200, 299])
    print(' acf/r0', [round(acf[k] / acf[0], 3) for k in [0, 1, 2, 3, 5, 8, 12, 20, 30, 50, 80, 120, 200, 299]])
    print(' mod/r0', [round(mod[k] / acf[0], 3) for k in [0, 1, 2, 3, 5, 8, 12, 20, 30, 50, 80, 120, 200, 299]])
    # per-quarter-ish variance (90-day chunks)
    ch = [np.nanstd(rr[i:i + 4400]) * 1e6 for i in range(0, len(rr), 4400)]
    print(' rms per 90 d (ppm):', [round(c) for c in ch])
