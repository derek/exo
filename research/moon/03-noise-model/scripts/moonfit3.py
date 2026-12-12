"""MASKING VERSION (moonfit3): moonfit2 plus `bad` (bool array aligned with t: points inside OTHER known planets' transits are given zero weight,
in the noise measurement, the straight-line flattening and the fit). With bad=None it is moonfit2.

Noise-model version of the TTS-0307 planet-plus-moon fit.

Three changes against TTS-0307/scripts/moonfit.py; the moon-orbit grid search (moonfit.fit) is reused unchanged:

1. SLOW-NOISE MODEL (noise='red'). The star's own noise is measured from its light curve away from the transits:
   the autocorrelation of the high-passed flux is fitted with white noise plus a sum of slow components
   (exponential memory of 0.5 h to 2 days, non-negative amounts). Every sum the fit needs is then weighted with the
   inverse of that covariance (generalised least squares) instead of treating points as independent. A straight line
   per transit is marginalised inside the same weighting (instead of being subtracted beforehand).
2. PLANET SHAPE FROM THE STAR'S OWN TRANSITS (template='own'). The planet's dip (size, impact parameter, speed,
   limb darkening, time and period offsets) is refitted to this star's transits before the moon fit; the catalogue
   shape is only the starting point. With template='catalogue' the TTS-0307 shape is used.
3. The statistic is a properly scaled chi-squared gain (no division by a white-noise variance).

    prep = prepare(t, f, tc, case, mask_tc=None, noise='red', template='own')
    out = moonfit.fit(prep)

Real and upside-down data go through exactly the same steps; nothing here knows which it was given.
"""
import numpy as np
from scipy.optimize import nnls, least_squares
from transit import moons
import moonfit as mf

TAUS_CAD = np.array([1., 3., 10., 30., 100.])      # memory times of the plain slow components, in cadences (0.5 h ... 2 d)
PERIODS_CAD = 12. * 1.25 ** np.arange(17)          # periods of the wave-like components (spots turning with the star), 6 h ... 9 d
DAMPS = (1., 4.)                                   # their memory, in periods
ACF_MAXLAG = 600                                   # most lags fitted (about 12 days)
HP_MIN_D, HP_MAX_D = 3.0, 12.0                     # running-median high-pass used only for measuring the noise: the window length, within these


def _atoms(lags):
    """Building blocks of the noise memory: each is a valid covariance, so any non-negative mix is one too."""
    A = [np.exp(-lags / tau) for tau in TAUS_CAD]
    for p in PERIODS_CAD:
        for dmp in DAMPS:
            A.append(np.exp(-lags / (dmp * p)) * np.cos(2 * np.pi * lags / p))
    return np.array(A).T


def noise_model(t, f, cad, mask_tc, mask_half, hp_days=3.0, bad=None):
    """Fit the star's noise autocovariance away from the masked windows. Returns dict(white, amps, var, sd)."""
    import pandas as pd
    keep = np.ones(len(t), bool) if bad is None else ~bad
    for x in mask_tc:
        keep &= np.abs(t - x) > mask_half
    tt, ff = t[keep], f[keep]
    idx = np.round((tt - t[0]) / cad).astype(int)
    n = idx.max() + 1
    x = np.full(n, np.nan); x[idx] = ff
    hp = float(np.clip(hp_days, HP_MIN_D, HP_MAX_D))
    w = int(round(hp / cad)) | 1
    med = pd.Series(x).rolling(w, center=True, min_periods=w // 3).median().to_numpy()
    r = x / med - 1.0
    sd = 1.4826 * np.nanmedian(np.abs(r - np.nanmedian(r)))
    r[np.abs(r) > 5 * sd] = np.nan                 # symmetric, so right-side-up and upside-down data are treated alike
    ok = np.isfinite(r)
    z = np.where(ok, r, 0.0); m = ok.astype(float)
    nlag = int(min(ACF_MAXLAG, w))
    nfft = 1 << int(np.ceil(np.log2(2 * n)))
    Fz, Fm = np.fft.rfft(z, nfft), np.fft.rfft(m, nfft)
    num = np.fft.irfft(Fz * np.conj(Fz), nfft)[:nlag + 1]
    den = np.fft.irfft(Fm * np.conj(Fm), nfft)[:nlag + 1]
    acf = num / np.maximum(den, 1.0)
    lags = np.arange(nlag + 1.)
    at = _atoms(lags)
    A = np.zeros((nlag + 1, at.shape[1] + 3))
    A[0, 0] = 1.0
    A[:, 1:-2] = at
    A[:, -2] = 1.0; A[:, -1] = -1.0                # a free constant (the high-pass pushes long lags below zero); not used in the covariance
    scale = acf[0]
    coef, _ = nnls(A, acf / scale)
    white = coef[0] * scale; amps = coef[1:-2] * scale
    if white < 0.05 * scale:                       # never let the covariance go singular
        white = 0.05 * scale
    return dict(white=float(white), amps=amps, var=float(scale), sd=float(sd), hp_days=hp)


def cov_of_lags(nm, lag):
    lag = np.abs(lag).astype(float)
    u, inv = np.unique(lag, return_inverse=True)
    r = _atoms(u) @ nm['amps']
    r[u == 0] += nm['white']
    return r[inv].reshape(lag.shape)


def refit_planet(wins, c, g, H):
    """The planet's own shape from this star's transits (white-noise least squares on line-flattened windows).
    Free: radius ratio, impact parameter, a/R*, limb darkening (q1, q2), a time offset and a per-transit-number drift.
    Returns dict(k, b, a_rs, u, dt, drift, ok)."""
    P = g['P']
    half = min(H, 1.5 * g['dur_d'] + 0.1)
    T, F, NN = [], [], []
    for (nrel, tt, ff) in wins:
        s = np.abs(tt) <= half
        T.append(tt[s]); F.append(ff[s]); NN.append(np.full(s.sum(), nrel))
    T, F, NN = np.concatenate(T), np.concatenate(F), np.concatenate(NN)
    u1, u2 = c.u
    q1 = (u1 + u2) ** 2; q2 = u1 / (2 * (u1 + u2)) if (u1 + u2) > 0 else 0.3
    x0 = np.array([g['k'], min(c.b, 0.95), g['a_rs'], q1, q2, 0.0, 0.0])
    lo = np.array([0.3 * g['k'], 0.0, 0.3 * g['a_rs'], 0.01, 0.01, -0.3 * g['dur_d'], -0.3 * g['dur_d']])
    hi = np.array([3.0 * g['k'], 1.0, 3.0 * g['a_rs'], 0.99, 0.99, 0.3 * g['dur_d'], 0.3 * g['dur_d']])
    tau = np.arange(-half - 0.35 * g['dur_d'] - 0.05, half + 0.35 * g['dur_d'] + 0.05, 2 / 1440.)

    def model(p):
        k, b, a, q1, q2, dt, dr = p
        u = (2 * np.sqrt(q1) * q2, np.sqrt(q1) * (1 - 2 * q2))
        fl = moons._body(tau, 0.0, P, k, a, b, u)
        return np.interp(T - dt - dr * NN, tau, fl, left=1.0, right=1.0)
    try:
        r = least_squares(lambda p: model(p) - F, x0, bounds=(lo, hi), x_scale=np.maximum(np.abs(x0), [1e-3, .3, 1, .3, .3, .01, .01]), max_nfev=80)
        k, b, a, q1, q2, dt, dr = r.x
        ok = bool(r.success) and np.all(np.isfinite(r.x))
    except Exception:
        ok = False
    if not ok:
        return dict(k=g['k'], b=c.b, a_rs=g['a_rs'], u=tuple(c.u), dt=0.0, drift=0.0, ok=False)
    return dict(k=float(k), b=float(b), a_rs=float(a), u=(float(2 * np.sqrt(q1) * q2), float(np.sqrt(q1) * (1 - 2 * q2))), dt=float(dt), drift=float(dr), ok=True)


def prepare(t, f, tc, c, mask_tc=None, noise='red', template='own', nm=None, bad=None, min_good_frac=0.6):
    g = moons._geometry(c)
    dur, H = g['dur_d'], moons.window_half_days(c)
    base = max(1.0, 1.5 * dur)
    cad = float(np.median(np.diff(t)))
    K = int(np.ceil(H / cad))
    Kb = int(np.ceil((H + base) / cad))
    nk = 2 * Kb + 1
    r_hill = g['r_hill_au'] * moons.AU_RSUN / c.r_star
    # ---- the transit windows (same acceptance rules as TTS-0307)
    rows = []
    for n, x in enumerate(tc):
        m = np.abs(t - x) <= H + base
        if m.sum() < 0.8 * (2 * (H + base) / cad):
            continue
        tt, ff = t[m] - x, f[m]
        bm = bad[m] if bad is not None else np.zeros(m.sum(), bool)
        out = (np.abs(tt) > H) & ~bm
        if out.sum() < 10 or (tt[out] < 0).sum() < 5 or (tt[out] > 0).sum() < 5:
            continue
        if (~bm[np.abs(tt) <= H]).mean() < min_good_frac:
            continue                                   # too much of the moon window is inside another planet's transit
        ff = ff / np.polyval(np.polyfit(tt[out], ff[out], 1), tt)
        k = np.round(tt / cad).astype(int)
        ok = np.abs(k) <= Kb
        k, tt, ff, out, bm = k[ok], tt[ok], ff[ok], out[ok], bm[ok]
        _, first = np.unique(k, return_index=True)
        k, tt, ff, out, bm = k[first], tt[first], ff[first], out[first], bm[first]
        rows.append(dict(n=n, x=x, k=k, tt=tt, ff=ff, out=out, bm=bm, s2=float(np.var(ff[out]))))
    N = len(rows)
    if N < mf.MIN_TRANSITS:
        return dict(n_used=N, ok=False)
    nn = np.array([r['n'] for r in rows], float)
    nn = (nn - nn.mean()) / max(1.0, np.ptp(nn))
    # ---- planet shape
    if template == 'own':
        pl = refit_planet([(nn[i], r['tt'], r['ff']) for i, r in enumerate(rows)], c, g, H)
    else:
        pl = dict(k=g['k'], b=c.b, a_rs=g['a_rs'], u=tuple(c.u), dt=0.0, drift=0.0, ok=True)
    v_p = 2 * np.pi * pl['a_rs'] / g['P']
    chord = np.sqrt(max((1 + pl['k']) ** 2 - pl['b'] ** 2, 0.01))
    dur_fit = float(g['P'] / np.pi * np.arcsin(min(1.0, chord / pl['a_rs'])))
    tau_t = np.arange(-(H + 1.0), H + 1.0 + 1 / 1440., 1 / 1440.)
    f_t = moons._body(tau_t, 0.0, g['P'], pl['k'], pl['a_rs'], pl['b'], pl['u'])
    dP = np.gradient(f_t, tau_t)
    a_max = mf.SEP_HI * r_hill * mf.MASS_HI ** (1 / 3.)
    Lmax = int(np.ceil(a_max / v_p / cad)) + 1
    J = int(np.ceil(0.75 * dur_fit / cad)) + 2
    nb = int(round(1.0 / mf.B_STEP)) + 1
    jj = np.arange(-J, J + 1)
    wj = 2 * J + 1
    pad = Lmax + J
    # ---- noise
    if noise == 'red':
        if nm is None:
            nm = noise_model(t, f, cad, np.concatenate([np.asarray(tc), np.asarray(mask_tc if mask_tc is not None else [])]), H + base, hp_days=2 * (H + base), bad=bad)
    else:
        nm = None
    NNm = np.zeros((4, 4)); Ny = np.zeros(4)
    dd = np.zeros(N); de = np.zeros(N); ee = np.zeros(N); dy = np.zeros(N); ey = np.zeros(N)
    Nd = np.zeros((N, 4)); Ne = np.zeros((N, 4))
    nl = 2 * Lmax + 1
    my = np.zeros((N, nb + 1, nl)); mm = np.zeros((N, nb + 1, nl)); dm = np.zeros((N, nb + 1, nl)); em = np.zeros((N, nb + 1, nl))
    Nm = np.zeros((N, nb + 1, nl, 4))
    s_idx = np.arange(-Lmax, Lmax + 1) + Kb + pad - J        # start of the template inside the padded grid, per lag

    def xc(v, tm):
        vp = np.concatenate([np.zeros(pad), v, np.zeros(pad)])
        return np.correlate(vp, tm, mode='valid')[s_idx]
    yWy = 0.0; ndata = 0
    def mt_of(eps):
        k0 = 0.01
        out = []
        for b in np.arange(0, 1.0 + 1e-9, mf.B_STEP):
            fl = moons._body(jj * cad + eps, 0.0, g['P'], k0, pl['a_rs'], b, pl['u'])
            out.append((fl - 1.0) / k0 ** 2)
        return np.array(out)
    for i, r in enumerate(rows):
        k, tt, ff = r['k'], r['tt'], r['ff']
        idx = k + Kb
        ni = len(k)
        tsh = tt - pl['dt'] - pl['drift'] * nn[i]              # time from the refitted transit centre
        inw = np.abs(tt) <= H
        Pk = np.where(inw, np.interp(tsh, tau_t, f_t, left=1.0, right=1.0), 1.0)
        dPk = np.where(inw, np.interp(tsh, tau_t, dP, left=0.0, right=0.0), 0.0)
        eps = float(np.mean(tt - k * cad)) - pl['dt'] - pl['drift'] * nn[i]
        # weights: inverse covariance with a straight line marginalised
        ig = np.where(~r['bm'])[0]                               # points inside other planets' transits get zero weight
        if nm is not None:
            C = cov_of_lags(nm, k[ig][:, None] - k[ig][None, :])
        else:
            C = np.eye(len(ig)) * r['s2']
        Wg = np.linalg.inv(C)
        B = np.vstack([np.ones(len(ig)), tt[ig] / (H + base)]).T
        WB = Wg @ B
        Wg = Wg - WB @ np.linalg.solve(B.T @ WB, WB.T)
        Wi = np.zeros((ni, ni)); Wi[np.ix_(ig, ig)] = Wg
        W = np.zeros((nk, nk)); W[np.ix_(idx, idx)] = Wi
        y = np.zeros(nk); y[idx] = ff - Pk
        cols = np.zeros((4, nk))
        cols[0, idx] = Pk - 1.0; cols[1, idx] = dPk; cols[2, idx] = nn[i] * dPk; cols[3, idx] = tsh * dPk
        d = np.zeros(nk); d[idx] = -dPk
        e = np.zeros(nk); e[idx] = tsh * dPk
        Wy, Wd, We, Wc = W @ y, W @ d, W @ e, cols @ W
        yWy += float(y @ Wy); ndata += len(ig) - 2
        NNm += Wc @ cols.T; Ny += cols @ Wy
        dd[i], de[i], ee[i], dy[i], ey[i] = d @ Wd, d @ We, e @ We, d @ Wy, e @ Wy
        Nd[i], Ne[i] = cols @ Wd, cols @ We
        mt = mt_of(eps)                                          # (nb, 2J+1)
        Wp = np.zeros((nk + 2 * pad, nk + 2 * pad)); Wp[pad:pad + nk, pad:pad + nk] = W
        sub = np.lib.stride_tricks.sliding_window_view(Wp, (wj, wj))[s_idx, s_idx]   # (nl, wj, wj)
        mm[i, :nb] = np.einsum('lij,bi,bj->bl', sub, mt, mt, optimize=True)
        for ib in range(nb):
            tm = mt[ib]
            my[i, ib] = xc(Wy, tm); dm[i, ib] = xc(Wd, tm); em[i, ib] = xc(We, tm)
            for a in range(4):
                Nm[i, ib, :, a] = xc(Wc[a], tm)
    NNi = np.linalg.pinv(NNm)
    chi2_planet = yWy - float(Ny @ NNi @ Ny)
    return dict(ok=True, n_used=N, sigma2=1.0, cad=cad, Lmax=Lmax, nb=nb, tcs=np.array([r['x'] for r in rows]),
                NNi=NNi, Ny=Ny, dd=dd, de=de, ee=ee, dy=dy, ey=ey, Nd=Nd, Ne=Ne, my=my, mm=mm, dm=dm, em=em, Nm=Nm,
                v_p=v_p, area_max=mf.AREA_MAX_FRAC * pl['k'] ** 2, b=pl['b'], r_hill=r_hill, P=g['P'], mp=moons.HOSTS[c.host]['mp_me'],
                r_star=c.r_star, span=float(np.ptp(t)), chi2_planet=chi2_planet, dof=ndata - 4, planet=pl, noise=nm)
