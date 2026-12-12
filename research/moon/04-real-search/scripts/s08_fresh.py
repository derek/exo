#!/usr/bin/env python3
"""Real moon search, one fresh Kepler star: arm A (the real star, frozen fit) + R1 real-star nulls (120 draws, seed 308 as in part 5).
Uses the part-5 functions unchanged (s06_realnull.py, moonfit3.py). Nothing is tuned.
    python s08_fresh.py <kepoi_name> <out_dir>
Env: NM_LC (light curves), NM_NBR (neighbours csv), NM_KOI (inputs csv), TT_SEARCHES, NM_SCRIPTS (folder with s06 + moonfit3), NM_QUICK (n_null)."""
import json, os, sys, time
SC = os.environ.get('NM_SCRIPTS', '/app/scripts'); sys.path.insert(0, SC)
import s06_realnull as s6
import numpy as np, pandas as pd
mf, mf3, moons, s1 = s6.mf, s6.mf3, s6.moons, s6.s1
s6.BUILDS = ('R1',)


def arm_A(row, lcdir):
    name = row.kepoi_name
    D = np.load(os.path.join(lcdir, name + '.npz')); t, f = D['t'], D['f']
    P = float(row.koi_period); t0 = float(row.koi_time0bk) + s1.BKJD_TO_BTJD
    base = s1.make_case(row, kind='none'); g = moons._geometry(base)
    H = moons.window_half_days(base) + max(1.0, 1.5 * g['dur_d'])
    n0 = int(np.floor((t.min() - t0) / P)) - 1; n1 = int(np.ceil((t.max() - t0) / P)) + 1
    tc = t0 + P * np.arange(n0, n1 + 1); real_tc = tc[(tc > t.min() - H) & (tc < t.max() + H)]
    NB = pd.read_csv(os.environ['NM_NBR']); NB = NB[(NB.kepid == int(row.kepid)) & (NB.kepoi_name != name)]
    bad = np.zeros(len(t), bool)
    for nr in NB.itertuples():
        Pn, T0n, dn = float(nr.koi_period), float(nr.koi_time0bk) + s1.BKJD_TO_BTJD, float(nr.koi_duration) / 24.
        ph = (t - T0n + 0.5 * Pn) % Pn - 0.5 * Pn
        bad |= np.abs(ph) < 0.75 * dn + 0.05
    p = mf3.prepare(t, f, real_tc, base, mask_tc=real_tc, noise='red', template='catalogue', bad=bad)
    ft = mf.fit(p)
    out = dict(A=ft, A_ok=bool(p.get('ok')), r_hill=float(p['r_hill']) if p.get('ok') else None, mp_me=float(moons.HOSTS[base.host]['mp_me']), rp_re=float(moons.HOSTS[base.host]['rp_re']))
    if p.get('ok') and ft.get('dchi2') is not None:       # the same fit with moons kept inside half the rule Hill radius (diagnostic only)
        orig = mf._grid; lim = 0.5 * p['r_hill']
        mf._grid = lambda pp: [(a, tm) for a, tm in orig(pp) if a <= lim + 1e-9]
        try:
            out['A_inner'] = mf.fit(p)
        finally:
            mf._grid = orig
    return out


if __name__ == '__main__':
    name, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    row = next(r for r in pd.read_csv(os.environ['NM_KOI']).itertuples() if r.kepoi_name == name)
    lc = os.environ['NM_LC']; T0 = time.time()
    A = arm_A(row, lc)
    r = s6.run_star(row, out, lc, seed_tag=308, n_null=int(os.environ.get('NM_QUICK', 120)))
    r.update(A); r['seconds_total'] = round(time.time() - T0)
    json.dump(r, open(os.path.join(out, name + '.json'), 'w'), default=float)
