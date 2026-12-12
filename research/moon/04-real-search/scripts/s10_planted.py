#!/usr/bin/env python3
"""Planted-moon catch rates, one fresh star: frozen part-5 fit (mask_cat variant), moons planted into the real curve (arm B of s04_masked), new draws (seed tag 309).
    python s10_planted.py <kepoi> <out_dir>      Env as s08 (NM_LC, NM_NBR, NM_KOI, NM_SCRIPTS, TT_SEARCHES)"""
import os, sys
sys.path.insert(0, os.environ.get('NM_SCRIPTS', '/app/scripts'))
import pandas as pd
import s04_masked as s4
s4.RADII = (0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5); s4.SEPS = (0.25,)
name, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
row = next(r for r in pd.read_csv(os.environ['NM_KOI']).itertuples() if r.kepoi_name == name)
s4.run_star(row, out, os.environ['NM_LC'], seed_tag=309, variants=('mask_cat',), n_b=8, arms=('B',))
