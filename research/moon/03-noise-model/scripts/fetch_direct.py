"""Same Kepler long-cadence files the DIPLO reader uses, fetched straight by KIC number (the reader's TIC look-up at MAST
took ~30 s a star on 10 Dec 2026). Same steps: PDCSAP / quarter median, quality 0, time in BKJD-2167, bright 5-sigma clip."""
import io, os, re, sys, json, urllib.request
import numpy as np, pandas as pd
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
TT = '/home/user/transit-trials/searches'
ARCH = 'https://archive.stsci.edu/missions/kepler/lightcurves/%s/%s/'
AWS = 'https://stpubdata.s3.amazonaws.com/kepler/public/lightcurves/%s/%s/'
def get(u, tries=3):
    for i in range(tries):
        try:
            return urllib.request.urlopen(u, timeout=60).read()
        except Exception as e:
            err = e
    raise err
def star(kepid):
    k = '%09d' % kepid
    listing = get(ARCH % (k[:4], k)).decode()
    names = sorted(set(re.findall(r'kplr%s-\d+_llc\.fits' % k, listing)))
    used = set()
    def one(n):
        try:
            b = get(ARCH % (k[:4], k) + n); used.add('archive.stsci.edu')
        except Exception:
            b = get(AWS % (k[:4], k) + n); used.add('stpubdata.s3.amazonaws.com')
        with fits.open(io.BytesIO(b)) as h:
            d = h[1].data
            f = np.asarray(d['PDCSAP_FLUX'], float); q = np.asarray(d['SAP_QUALITY'], np.int64)
            med = np.nanmedian(f[(q == 0) & np.isfinite(f)])
            return np.asarray(d['TIME'], float) - 2167.0, f / med, q
    with ThreadPoolExecutor(8) as ex:
        got = list(ex.map(one, names))
    t = np.concatenate([g[0] for g in got]); f = np.concatenate([g[1] for g in got]); q = np.concatenate([g[2] for g in got])
    o = np.argsort(t, kind='stable'); t, f, q = t[o], f[o], q[o]
    ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
    t, f = t[ok], f[ok]
    o = np.argsort(t); t, f = t[o], f[o]
    med = pd.Series(f).rolling(49, center=True, min_periods=10).median().to_numpy()
    sd = 1.4826 * np.nanmedian(np.abs(f - med))
    keep = ~(f - med > 5 * sd)
    return t[keep], f[keep], sorted(used), len(names)
out = sys.argv[1]
for r in pd.read_csv(TT + '/TTS-0306/data/koi_inputs.csv').itertuples():
    p = os.path.join(out, r.kepoi_name + '.npz')
    if len(sys.argv) > 2 and r.kepoi_name not in sys.argv[2:]: continue
    if os.path.exists(p): continue
    try:
        t, f, src, nf = star(int(r.kepid))
        np.savez_compressed(p, t=t, f=f, src=json.dumps(src + ['direct by KIC', '%d files' % nf]))
        print(r.kepoi_name, len(t), src, nf, flush=True)
    except Exception as e:
        print(r.kepoi_name, 'FAILED', repr(e), flush=True)
