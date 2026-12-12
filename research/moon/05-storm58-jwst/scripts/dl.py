import requests, sys, os, time
seg = int(sys.argv[1]); chan = sys.argv[2] if len(sys.argv) > 2 else 'nrcb1'
name = 'jw08155001001_02103_00001-seg%03d_%s_rateints.fits' % (seg, chan)
out = '/tmp/jwst/' + name
uri = 'mast:JWST/product/' + name
for attempt in range(4):
    try:
        have = os.path.getsize(out + '.part') if os.path.exists(out + '.part') else 0
        h = {'Range': 'bytes=%d-' % have} if have else {}
        t = time.time()
        with requests.get('https://mast.stsci.edu/api/v0.1/Download/file', params={'uri': uri}, headers=h, stream=True, timeout=120) as r:
            if have and r.status_code != 206:
                have = 0; open(out + '.part', 'wb').close()
            with open(out + '.part', 'ab') as f:
                for ch in r.iter_content(1 << 20): f.write(ch)
        os.rename(out + '.part', out); print(name, 'done', os.path.getsize(out), round(time.time() - t), 's', flush=True); break
    except Exception as e:
        print(name, 'retry', attempt, repr(e), flush=True); time.sleep(10)
