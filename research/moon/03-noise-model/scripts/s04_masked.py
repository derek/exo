#!/usr/bin/env python3
"""Noise-model run, one star: arms A (real, nothing planted), C (120 upside-down nulls), B (planted moons, rule mass).
Same stars, same random draws as TTS-0307 when seed_tag=307 (arm BH is not re-run; it came last, so the draws match).
    python s01_star.py <kepoi_name> <out_dir> [seed_tag] [variants, comma separated: white_cat,red_cat,red_own,white_own]
Reads the light curve saved by fetch_direct.py from $NM_LC. Raw numbers only; s02 sets cutoffs."""
import hashlib, json, os, sys, time
import numpy as np, pandas as pd
TT = os.environ.get('TT_SEARCHES', '/home/user/transit-trials/searches')
sys.path.insert(0, TT + '/TTS-0307/scripts'); sys.path.insert(0, TT + '/TTS-0306/scripts')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib.util
_sp = importlib.util.spec_from_file_location('s1_0306', TT + '/TTS-0306/scripts/s01_star.py'); s1 = importlib.util.module_from_spec(_sp)
sys.modules['lccache'] = type(sys)('lccache')      # TTS-0306's script imports the reader; not needed here (curves are saved)
_sp.loader.exec_module(s1)
import moonfit as mf, moonfit3 as mf2
from transit import moons

N_NULL, N_B = 120, 6
RADII = (0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5)
SEPS = (0.10, 0.25, 0.40)
RULE = s1.mass_of
VAR = dict(mask_cat=('red', 'catalogue'), white_cat=('white', 'catalogue'), red_cat=('red', 'catalogue'), red_own=('red', 'own'), white_own=('white', 'own'))


def run_star(row, out, lcdir, seed_tag=307, variants=('red_own',), n_null=N_NULL, n_b=N_B, old=False, arms=('A', 'C', 'B')):
    name = row.kepoi_name
    res = dict(kepoi=name, kepid=int(row.kepid), cdpp6=float(row.rrmscdpp06p0), P=float(row.koi_period), seed_tag=seed_tag, variants=list(variants))
    T0 = time.time()
    D = np.load(os.path.join(lcdir, name + '.npz')); t, f = D['t'], D['f']; res['sources_used'] = json.loads(str(D['src']))
    P = float(row.koi_period); t0 = float(row.koi_time0bk) + s1.BKJD_TO_BTJD
    s1.mass_of = RULE
    base = s1.make_case(row, kind='none')
    g = moons._geometry(base)
    H = moons.window_half_days(base) + max(1.0, 1.5 * g['dur_d'])
    n0 = int(np.floor((t.min() - t0) / P)) - 1; n1 = int(np.ceil((t.max() - t0) / P)) + 1
    res.update(rp_re=float(moons.HOSTS[base.host]['rp_re']), mass_me=float(moons.HOSTS[base.host]['mp_me']), dur_h=g['dur_d'] * 24, hill_half_d=g['hill_half_d'])

    def epochs(off):
        tc = t0 + P * (np.arange(n0, n1 + 1) + off)
        return tc[(tc > t.min() - H) & (tc < t.max() + H)]
    real_tc = epochs(0.0)
    NB = pd.read_csv(os.environ.get('NM_NBR', '/tmp/nm/neighbours_all.csv')); NB = NB[(NB.kepid == int(row.kepid)) & (NB.kepoi_name != name)]
    bad = np.zeros(len(t), bool)
    for nr in NB.itertuples():
        Pn, T0n, dn = float(nr.koi_period), float(nr.koi_time0bk) + s1.BKJD_TO_BTJD, float(nr.koi_duration) / 24.
        ph = (t - T0n + 0.5 * Pn) % Pn - 0.5 * Pn
        bad |= np.abs(ph) < 0.75 * dn + 0.05              # same rule for real, upside-down and planted curves
    res['n_masked'] = int(bad.sum()); res['neighbours'] = list(NB.kepoi_name)
    rng = np.random.default_rng(np.random.SeedSequence([seed_tag, int(row.kepid)]))
    f_up = 2.0 - f
    cases = []

    def run(arm, ff, off, kind, rad=0.0, sep=0.0, sepbin=0.0, ratio=False, planet=True):
        s1.mass_of = RULE
        c = s1.make_case(row, kind=kind, moon_re=rad, sep_hill=sep, sep_bin=sepbin, moon_density=0.8,
                         phase0=float(rng.uniform(0, 2 * np.pi)), incl_deg=float(rng.uniform(0, 30)), seed=int(rng.integers(1, 2 ** 31)))
        phys = moons.physical(c)
        qtrue = float(moons._geometry(c)['q']) if kind == 'moon' else 0.0
        tc = epochs(off)
        if kind == 'moon' and not phys:
            return
        if arm not in arms and arm[0] not in arms:
            return
        f2 = ff * s1.planted(c, t, tc, ratio_to=ratio) if planet else ff
        b0 = s1.make_case(row, kind='none')
        r = dict(arm=arm, off=float(off), kind=kind, moon_re=rad, sep_bin=sepbin, sep=float(sep), q=qtrue, phase0=c.phase0, incl=c.incl_deg, seed=c.seed)
        if old:
            ft = mf.fit(mf.prepare(t, f2, tc, b0)); r.update(old_dchi2=ft.get('dchi2'), old_n=ft.get('n_used'))
        for v in variants:
            p = mf2.prepare(t, f2, tc, b0, mask_tc=real_tc, noise=VAR[v][0], template=VAR[v][1], bad=bad)
            ft = mf.fit(p)
            r.update({v + '_dchi2': ft.get('dchi2'), v + '_n': ft.get('n_used'), v + '_q': ft.get('q'), v + '_moon_re': ft.get('moon_re')})
            if p.get('ok'):
                r.update({v + '_chi2dof': p['chi2_planet'] / max(1, p['dof']), v + '_k': p['planet']['k'], v + '_b': p['planet']['b'], v + '_refit_ok': p['planet']['ok']})
                if p['noise'] is not None and arm == 'A':
                    res[v + '_noise'] = dict(white=p['noise']['white'], slow_rms=float(np.sqrt(p['noise']['amps'].sum())), hp_days=p['noise']['hp_days'])
        cases.append(r)
    run('A', f, 0.0, 'none', planet=False)
    for i in range(n_null):
        band = i % 4
        lo = 0.15 + band * 0.175
        run('C%d' % band, f_up, rng.uniform(lo, lo + 0.175), 'none')
    for rad in RADII:
        for sb in SEPS:
            for i in range(n_b):
                jit = float(np.exp(rng.uniform(-.25, .25)))
                run('B', f, 0.0, 'moon', rad, sb * jit, sb, ratio=True)
    res['cases'] = cases
    res['n_transits_in_span'] = int(len(real_tc))
    res['seconds'] = round(time.time() - T0)
    key = json.dumps([{k: c[k] for k in ('arm', 'off', 'kind', 'moon_re', 'sep_bin', 'sep', 'phase0', 'incl', 'seed')} for c in cases], sort_keys=True)
    res['answer_key_sha256'] = hashlib.sha256(key.encode()).hexdigest()
    json.dump(res, open(os.path.join(out, name + '.json'), 'w'))
    print(name, 'ok', len(cases), 'cases', res['seconds'], 's', flush=True)
    return res


if __name__ == '__main__':
    name, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    tag = int(sys.argv[3]) if len(sys.argv) > 3 else 307
    variants = tuple(sys.argv[4].split(',')) if len(sys.argv) > 4 else ('red_own',)
    row = next(r for r in pd.read_csv(TT + '/TTS-0306/data/koi_inputs.csv').itertuples() if r.kepoi_name == name)
    kw = {}
    if os.environ.get('NM_QUICK'):
        nn, nb = os.environ['NM_QUICK'].split(','); kw = dict(n_null=int(nn), n_b=int(nb))
    run_star(row, out, os.environ.get('NM_LC', '/tmp/nm/lc'), seed_tag=tag, variants=variants, old=bool(os.environ.get('NM_OLD')), **kw)
