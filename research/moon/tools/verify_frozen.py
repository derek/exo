#!/usr/bin/env python3
"""Check the frozen-plan fingerprints (SHA-256) against the files in this folder.

The hash files (03-noise-model/hashes/, 04-real-search/hashes/) were written on the machines that ran the work, so they
name the files by their old paths. This script looks each file up by its file name anywhere under research/moon/ and
compares the hash. A file whose copy is missing here is reported as MISSING, never as a pass.

    python tools/verify_frozen.py            # from research/moon/
"""
import hashlib, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
index = {}
for d, _, files in os.walk(ROOT):
    for f in files:
        index.setdefault(f, []).append(os.path.join(d, f))

# 04-real-search/inputs/koi_inputs_fresh77.csv was stage/koi_inputs.csv when frozen
ALIASES = {('04-real-search', 'koi_inputs.csv'): 'koi_inputs_fresh77.csv'}

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

bad = 0
for d, _, files in os.walk(ROOT):
    if os.path.basename(d) != 'hashes':
        continue
    for hf in sorted(files):
        print('==', os.path.relpath(os.path.join(d, hf), ROOT))
        for line in open(os.path.join(d, hf)):
            parts = line.split(None, 1)
            if len(parts) != 2 or len(parts[0]) != 64:
                continue  # a note line, not a hash line
            want, name = parts[0], os.path.basename(parts[1].strip())
            top = os.path.relpath(d, ROOT).split(os.sep)[0]   # prefer the same numbered folder
            name = ALIASES.get((top, name), name)               # files renamed when copied here
            allc = [p for p in index.get(name, []) if os.sep + 'hashes' + os.sep not in p]
            cands = [p for p in allc if os.path.relpath(p, ROOT).split(os.sep)[0] == top] or \
                    [p for p in allc if '02-kepler' not in p]   # e.g. part 6 reuses 03-noise-model/scripts files
            if not cands:
                print('  MISSING  ', name); bad += 1; continue
            ok = any(sha(p) == want for p in cands)
            print('  %-8s %s' % ('ok' if ok else 'DIFFERS', name))
            bad += not ok
print('all fingerprints match' if not bad else '%d file(s) missing or different' % bad)
sys.exit(1 if bad else 0)
