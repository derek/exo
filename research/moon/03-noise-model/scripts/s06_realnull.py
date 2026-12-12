#!/usr/bin/env python3
"""Part 5, one star: real-star nulls. Right-side-up real curve + a planet-only dip at moon-free times whose transit-to-transit variation
is copied from the star's own real transits. Builds R1 (individual-fit dips, primary) and R2 (copied observed windows, stress test).
Same fit as part 4 (moonfit3, noise model + catalogue shape + neighbours masked). Arms A and B are NOT re-run (part-4 numbers are reused).
    python s06_realnull.py <kepoi_name> <out_dir> [seed_tag=308]
Reads $NM_LC/<kepoi>.npz, $NM_NBR (neighbours csv), $TT_SEARCHES (transit-trials searches folder). Env NM_QUICK=<n_null> for a smoke test."""
import hashlib, json, os, sys, time
import numpy as np, pandas as pd
from scipy.optimize import least_squares
TT = os.environ.get('TT_SEARCHES', '/home/user/transit-trials/searches')
sys.path.insert(0, TT + '/TTS-0307/scripts'); sys.path.insert(0, TT + '/TTS-0306/scripts')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib.util
_sp = importlib.util.spec_from_file_location('s1_0306', TT + '/TTS-0306/scripts/s01_star.py'); s1 = importlib.util.module_from_spec(_sp)
sys.modules['lccache'] = type(sys)('lccache')
_sp.loader.exec_module(s1)
import moonfit as mf, moonfit3 as mf3
from transit import moons

N_NULL = 120
BUILDS = ('R1', 'R2')


def fit_transit(t, f, x, g, c):
    """One real transit on its own: catalogue shape, free time shift, depth scale, duration scale, straight baseline.
    Returns dict(dt, ks, s, ok, n) from a white-noise least squares on the window."""
    dur = g['dur_d']; W = 2.0 * dur + 0.3
    m = np.abs(t - x) <= W
    if m.sum() < 0.6 * (2 * W / 0.0204):
        return dict(ok=False, n=int(m.sum()))
    tt, ff = t[m] - x, f[m]
    def body(p):
        dt, ks, s = p[:3]
        return moons._body(tt, dt, g['P'] / s, g['k'] * ks, g['a_rs'], c.b, c.u)
    def res(p):
        return (p[3] + p[4] * tt / W) * body(p) - ff
    x0 = [0.0, 1.0, 1.0, np.median(ff), 0.0]
    lo = [-0.5 * dur, 0.3, 0.5, 0.9 * np.median(ff), -0.01]; hi = [0.5 * dur, 3.0, 2.0, 1.1 * np.median(ff), 0.01]
    try:
        r = least_squares(res, x0, bounds=(lo, hi), x_scale=[0.02, 0.2, 0.2, 1e-3, 1e-3], max_nfev=100)
        return dict(dt=float(r.x[0]), ks=float(r.x[1]), s=float(r.x[2]), ok=bool(r.success), n=int(m.sum()))
    except Exception:
        return dict(ok=False, n=int(m.sum()))


def build_R1(t, f, shift_tc, real_params, g, c):
    """f * the star's own individually fitted dips, placed at the shifted epochs."""
    mult = np.ones(len(t)); W = 2.0 * g['dur_d'] + 0.3
    for x, p in zip(shift_tc, real_params):
        if not p['ok']:
            continue
        sel = np.abs(t - x) < W
        if sel.any():
            mult[sel] = moons._body(t[sel] - x, p['dt'], g['P'] / p['s'], g['k'] * p['ks'], g['a_rs'], c.b, c.u)
    return f * mult


def observed_windows(t, f, real_tc, bad, g, cad):
    """Flattened observed ratio around each real transit (baseline from outside 0.75 dur + 0.05 d), points in other planets' transits set to 1."""
    dur = g['dur_d']; W = 2.0 * dur + 0.3; out = []
    for x in real_tc:
        m = np.abs(t - x) <= W
        if m.sum() < 0.6 * (2 * W / cad):
            out.append(None); continue
        tt, ff, bm = t[m] - x, f[m], bad[m]
        base = (np.abs(tt) > 0.75 * dur + 0.05) & ~bm
        if base.sum() < 8:
            out.append(None); continue
        ratio = ff / np.polyval(np.polyfit(tt[base], ff[base], 1), tt)
        ratio[bm] = 1.0
        out.append((tt, ratio))
    return out


def build_R2(t, f, shift_tc, wins, cad, g):
    mult = np.ones(len(t)); W = 2.0 * g['dur_d'] + 0.3
    for x, w in zip(shift_tc, wins):
        if w is None:
            continue
        tt, ratio = w
        sel = np.abs(t - x) < W
        if not sel.any():
            continue
        ts = t[sel] - x
        v = np.interp(ts, tt, ratio, left=1.0, right=1.0)
        j = np.clip(np.searchsorted(tt, ts), 1, len(tt) - 1)
        gap = np.minimum(np.abs(tt[j] - ts), np.abs(tt[j - 1] - ts)) > 1.5 * cad
        v[gap] = 1.0
        mult[sel] = v
    return f * mult


def run_star(row, out, lcdir, seed_tag=308, n_null=N_NULL):
    name = row.kepoi_name
    res = dict(kepoi=name, kepid=int(row.kepid), seed_tag=seed_tag, builds=list(BUILDS))
    T0 = time.time()
    D = np.load(os.path.join(lcdir, name + '.npz')); t, f = D['t'], D['f']
    P = float(row.koi_period); t0 = float(row.koi_time0bk) + s1.BKJD_TO_BTJD
    base = s1.make_case(row, kind='none'); g = moons._geometry(base)
    H = moons.window_half_days(base) + max(1.0, 1.5 * g['dur_d'])
    cad = float(np.median(np.diff(t)))
    n0 = int(np.floor((t.min() - t0) / P)) - 1; n1 = int(np.ceil((t.max() - t0) / P)) + 1
    def epochs(off):
        tc = t0 + P * (np.arange(n0, n1 + 1) + off)
        return tc[(tc > t.min() - H) & (tc < t.max() + H)]
    real_tc = epochs(0.0)
    NB = pd.read_csv(os.environ.get('NM_NBR', '/tmp/nm/neighbours_all.csv')); NB = NB[(NB.kepid == int(row.kepid)) & (NB.kepoi_name != name)]
    bad = np.zeros(len(t), bool)
    for nr in NB.itertuples():
        Pn, T0n, dn = float(nr.koi_period), float(nr.koi_time0bk) + s1.BKJD_TO_BTJD, float(nr.koi_duration) / 24.
        ph = (t - T0n + 0.5 * Pn) % Pn - 0.5 * Pn
        bad |= np.abs(ph) < 0.75 * dn + 0.05
    res['n_masked'] = int(bad.sum()); res['neighbours'] = list(NB.kepoi_name)
    params = [fit_transit(t, f, x, g, base) for x in real_tc]
    wins = observed_windows(t, f, real_tc, bad, g, cad)
    res['real_transit_fits'] = [dict(x=float(x), **p) for x, p in zip(real_tc, params)]
    rng = np.random.default_rng(np.random.SeedSequence([seed_tag, int(row.kepid)]))
    cases = []
    for i in range(n_null):
        band = i % 4; lo = 0.15 + band * 0.175
        off = float(rng.uniform(lo, lo + 0.175))
        shift_tc = real_tc + off * P                      # the shifted copy of every real transit
        # only epochs that carry a copy of a real transit (both builds, so they are paired) are fitted; same rule as the real windows
        has = np.array([p['ok'] and w is not None for p, w in zip(params, wins)], bool)
        inside = (shift_tc > t.min() - H) & (shift_tc < t.max() + H)
        tc = shift_tc[has & inside]
        for b in BUILDS:
            if b == 'R1':
                f2 = build_R1(t, f, shift_tc, params, g, base)
            else:
                f2 = build_R2(t, f, shift_tc, wins, cad, g)
            p = mf3.prepare(t, f2, tc, base, mask_tc=real_tc, noise='red', template='catalogue', bad=bad)
            ft = mf.fit(p)
            r = dict(arm='%s%d' % (b, band), build=b, band=band, off=off, dchi2=ft.get('dchi2'), n=ft.get('n_used'))
            if p.get('ok'):
                r['chi2dof'] = p['chi2_planet'] / max(1, p['dof'])
            cases.append(r)
    # arm-A-style real score is not recomputed: part 4 has it
    res['cases'] = cases
    res['n_transits_in_span'] = int(len(real_tc)); res['seconds'] = round(time.time() - T0)
    res['offsets_sha256'] = hashlib.sha256(json.dumps([c['off'] for c in cases]).encode()).hexdigest()
    json.dump(res, open(os.path.join(out, name + '.json'), 'w'))
    print(name, 'ok', len(cases), 'cases', res['seconds'], 's', flush=True)
    return res


if __name__ == '__main__':
    name, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    tag = int(sys.argv[3]) if len(sys.argv) > 3 else 308
    row = next(r for r in pd.read_csv(TT + '/TTS-0306/data/koi_inputs.csv').itertuples() if r.kepoi_name == name)
    run_star(row, out, os.environ.get('NM_LC', '/tmp/nm/lc'), seed_tag=tag, n_null=int(os.environ.get('NM_QUICK', N_NULL)))
