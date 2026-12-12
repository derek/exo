"""Real moon search on Modal: one container per fresh Kepler star runs scripts/s10_planted.py (frozen part-5 fit, nothing tuned). Results -> Volume exomoon-planted-results."""
import os, subprocess, shutil, time
import modal
RS = '/mnt/project-files/exomoons/real-search'; NM = '/mnt/project-files/exomoons/noise-model'
TTS = os.environ.get('TT_SEARCHES', '/home/user/transit-trials/searches')
image = (modal.Image.debian_slim(python_version='3.13')
         .pip_install('diplo==0.20.1', 'numpy', 'scipy', 'pandas', 'batman-package', 'setuptools<81')
         .env({'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'PYTHONUNBUFFERED': '1'})
         .add_local_dir(RS + '/stage/scripts', '/app/scripts', copy=True)
         .add_local_dir(RS + '/lightcurves', '/app/lc', copy=True)
         .add_local_file(RS + '/stage/neighbours_fresh.csv', '/app/neighbours_fresh.csv', copy=True)
         .add_local_file(RS + '/stage/koi_inputs.csv', '/app/koi_inputs.csv', copy=True)
         .add_local_dir(TTS + '/TTS-0306/scripts', '/app/searches/TTS-0306/scripts', copy=True)
         .add_local_file(TTS + '/TTS-0306/data/koi_inputs.csv', '/app/searches/TTS-0306/data/koi_inputs.csv', copy=True)
         .add_local_dir(TTS + '/TTS-0307/scripts', '/app/searches/TTS-0307/scripts', copy=True))
vol = modal.Volume.from_name('exomoon-planted-results', create_if_missing=True)
app = modal.App('exomoon-planted')


@app.function(image=image, cpu=2, memory=4096, timeout=3 * 3600, retries=0, volumes={'/out': vol})
def run_star(name: str, run: str, n_null: int = 120):
    out = '/tmp/o'; os.makedirs(out, exist_ok=True)
    env = dict(os.environ, NM_LC='/app/lc', NM_NBR='/app/neighbours_fresh.csv', NM_KOI='/app/koi_inputs.csv', TT_SEARCHES='/app/searches', NM_SCRIPTS='/app/scripts', NM_QUICK=str(n_null))
    t0 = time.time()
    p = subprocess.run(['python', '-I', '/app/scripts/s10_planted.py', name, out], env=env, capture_output=True, text=True)
    dst = f'/out/{run}'; os.makedirs(dst, exist_ok=True)
    if p.returncode == 0 and os.path.exists(f'{out}/{name}.json'):
        shutil.copy(f'{out}/{name}.json', f'{dst}/{name}.json')
    open(f'{dst}/{name}.log', 'w').write((p.stdout or '') + '\n' + (p.stderr or '')[-3000:])
    vol.commit()
    return dict(name=name, rc=p.returncode, seconds=round(time.time() - t0))
