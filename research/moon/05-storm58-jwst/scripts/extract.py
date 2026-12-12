#!/usr/bin/env python3
"""STORM 58 check, step 1: forced aperture photometry of every bright star in the NIRCam field, every integration of one segment.
    python extract.py sources <seg_file.fits> <out_sources.npz>   # detect sources on the median of the first 5 integrations
    python extract.py phot <seg_file.fits> <sources.npz> <out.npz>
Aperture r=3 px, background = median of an annulus 7-11 px (so nebular light is subtracted locally). Fixed positions (the pointing is steady within a visit)."""
import sys, numpy as np
from astropy.io import fits
import scipy.ndimage as ndi
from scipy.ndimage import maximum_filter, median_filter
R_AP, R_IN, R_OUT, H = 3.0, 7.0, 11.0, 12
yy, xx = np.mgrid[-H:H + 1, -H:H + 1]; rr = np.hypot(yy, xx)
AP = rr <= R_AP; AN = (rr >= R_IN) & (rr <= R_OUT)

def sources(fn, out):
    f = fits.open(fn, memmap=True)
    im = np.nanmedian(np.array(f['SCI'].data[:5]), axis=0)
    bg = median_filter(np.nan_to_num(im, nan=np.nanmedian(im)), size=31, mode='nearest')
    d = np.nan_to_num(im - bg)
    sm = ndi.gaussian_filter(d, 1.2)
    sd = 1.4826 * np.nanmedian(np.abs(sm))
    pk = (sm == maximum_filter(sm, size=11)) & (sm > 10 * sd)
    ys, xs = np.nonzero(pk)
    ok = (ys > H + 1) & (ys < 2048 - H - 2) & (xs > H + 1) & (xs < 2048 - H - 2)
    ys, xs, pv = ys[ok], xs[ok], sm[ys[ok], xs[ok]]
    dq = fits.getdata(fn, 'DQ', memmap=False)[0]
    sat = np.array([((dq[y - 3:y + 4, x - 3:x + 4] & 2) != 0).any() for y, x in zip(ys, xs)])
    print('detected', len(ys), 'saturated', sat.sum())
    np.savez(out, y=ys, x=xs, peak=pv, sat=sat, noise=sd)

def phot(fn, src, out):
    S = np.load(src); y, x = S['y'], S['x']; n = len(y)
    f = fits.open(fn, memmap=True)
    N = f['SCI'].data.shape[0]
    t = f['INT_TIMES'].data
    flux = np.full((N, n), np.nan); bgv = np.full((N, n), np.nan); flag = np.zeros((N, n), bool)
    dqall = fits.getdata(fn, 'DQ', memmap=False)
    iy = y[:, None, None] + yy[None]; ix = x[:, None, None] + xx[None]
    for k in range(N):
        im = np.array(f['SCI'].data[k]); dq = dqall[k]
        cut = im[iy, ix]; cq = dq[iy, ix]
        bad = np.isnan(cut) | ((cq & 1) != 0)
        an = np.where(AN[None] & ~bad, cut, np.nan)
        b = np.nanmedian(an.reshape(n, -1), axis=1)
        ap = np.where(AP[None] & ~bad, cut - b[:, None, None], 0.0)
        flux[k] = ap.sum(axis=(1, 2))
        bgv[k] = b
        flag[k] = (bad & AP[None]).any(axis=(1, 2)) | (((cq & 2) != 0) & AP[None]).any(axis=(1, 2))
    np.savez(out, bjd=np.asarray(t['int_mid_BJD_TDB'], float), mjd=np.asarray(t['int_mid_MJD_UTC'], float), flux=flux, bg=bgv, flag=flag, intnum=np.asarray(t['integration_number']))

if __name__ == '__main__':
    if sys.argv[1] == 'sources': sources(sys.argv[2], sys.argv[3])
    else: phot(sys.argv[2], sys.argv[3], sys.argv[4])
