#!/usr/bin/env python3
"""python ctl.py start <run> [star ...] | status | cancel | fetch <run> <dir>   (needs the modal env, deployed app exomoon-planted)"""
import json, os, sys
import modal
H = os.path.dirname(os.path.abspath(__file__)); CALLS = H + '/calls_planted.json'
STARS = [l.strip() for l in open(H + '/../stars_measured74.txt') if l.strip()]
cmd = sys.argv[1]
if cmd == 'start':
    run = sys.argv[2]; names = sys.argv[3:] or STARS
    f = modal.Function.from_name('exomoon-planted', 'run_star')
    calls = {n: f.spawn(n, run).object_id for n in names}
    json.dump(dict(run=run, calls=calls), open(CALLS, 'w'), indent=1); print('started', len(calls), 'containers for run', run)
elif cmd in ('status', 'cancel'):
    d = json.load(open(CALLS)); done = {}; pend = []
    for n, cid in d['calls'].items():
        fc = modal.FunctionCall.from_id(cid)
        if cmd == 'cancel':
            fc.cancel(); continue
        try:
            done[n] = fc.get(timeout=0)
        except TimeoutError:
            pend.append(n)
        except Exception as e:
            done[n] = 'ERROR %s' % str(e)[:120]
    if cmd == 'cancel': print('cancelled', len(d['calls']))
    else:
        print('run', d['run'], 'finished', len(done), 'running/queued', len(pend)); 
        for n, r in done.items(): print(' ', n, r)
        print('pending:', ' '.join(pend))
elif cmd == 'fetch':
    os.system('modal volume get -f exomoon-planted-results /%s %s' % (sys.argv[2], sys.argv[3]))
