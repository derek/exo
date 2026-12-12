"""Part 5 on Modal: one container per star runs scripts/s06_realnull.py; results land in a Volume.
Deploy:  modal deploy realnull_app.py          Control: python ctl.py start|status|cancel|fetch   (spawned function calls, ids in calls.json)
The container has no network use: light curves, neighbours table and the TTS-0306/0307 helper scripts are baked into the image."""
import json, os, subprocess, shutil, time
import modal

HERE = os.path.dirname(os.path.abspath(__file__))
NM = os.path.abspath(os.path.join(HERE, '..'))
TTS = os.environ.get('TT_SEARCHES', '/home/user/transit-trials/searches')
image = (modal.Image.debian_slim(python_version='3.13')
         .pip_install('diplo==0.20.1', 'numpy', 'scipy', 'pandas', 'batman-package', 'setuptools<81')
         .env({'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'PYTHONUNBUFFERED': '1'})
         .add_local_dir(NM + '/scripts', '/app/scripts', copy=True)
         .add_local_dir(NM + '/lightcurves', '/app/lc', copy=True)
         .add_local_file(NM + '/data/neighbours_all.csv', '/app/neighbours_all.csv', copy=True)
         .add_local_dir(TTS + '/TTS-0306/scripts', '/app/searches/TTS-0306/scripts', copy=True)
         .add_local_file(TTS + '/TTS-0306/data/koi_inputs.csv', '/app/searches/TTS-0306/data/koi_inputs.csv', copy=True)
         .add_local_dir(TTS + '/TTS-0307/scripts', '/app/searches/TTS-0307/scripts', copy=True))
vol = modal.Volume.from_name('exomoon-realnull-results', create_if_missing=True)
app = modal.App('exomoon-realnull')


@app.function(image=image, cpu=2, memory=4096, timeout=3 * 3600, retries=0, volumes={'/out': vol})
def run_star(name: str, run: str, n_null: int = 120):
    out = '/tmp/o'; os.makedirs(out, exist_ok=True)
    env = dict(os.environ, NM_LC='/app/lc', NM_NBR='/app/neighbours_all.csv', TT_SEARCHES='/app/searches', NM_QUICK=str(n_null))
    t0 = time.time()
    p = subprocess.run(['python', '-I', '/app/scripts/s06_realnull.py', name, out], env=env, capture_output=True, text=True)
    dst = f'/out/{run}'; os.makedirs(dst, exist_ok=True)
    if p.returncode == 0 and os.path.exists(f'{out}/{name}.json'):
        shutil.copy(f'{out}/{name}.json', f'{dst}/{name}.json')
    open(f'{dst}/{name}.log', 'w').write((p.stdout or '') + '\n' + (p.stderr or '')[-3000:])
    vol.commit()
    return dict(name=name, rc=p.returncode, seconds=round(time.time() - t0))
