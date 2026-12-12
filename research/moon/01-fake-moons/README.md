# 01 Fake moons: the generator and the cheap screens

**What this is.** Before searching real stars for moons, we needed a way to know what a search *would* catch. The answer is a **fake-moon generator**: it builds the light curve of a star with a planet and one moon, with the moon's size, distance and orbit chosen by us, so the correct answer is known. Run the same search over thousands of fakes and you learn how small a moon it can see.

**Result (simulated, best case).** On clean simulated light curves, three cheap screens catch 90% of moons at about 1.0 to 1.3 Earth radii around a quiet star's giant planet and need about 2 to 3 Earth radii on a noisy star. Real Kepler data turns out worse (see [02-kepler-sensitivity](../02-kepler-sensitivity/)). Two controls matter: a neighbouring planet fools the timing screen on 80 to 100% of cases, and a starspot fools it on quiet stars. The screens find candidates to look at; they can't name a moon. Nothing here is a moon search result: no real star was looked at.

Full plain-language write-up: [MOON_SENSITIVITY.md](MOON_SENSITIVITY.md) (5 Dec 2026).

## Files
| File | What it holds |
|---|---|
| [MOON_SENSITIVITY.md](MOON_SENSITIVITY.md) | The write-up: what was built, how it was graded, the sensitivity table, the controls, a mistake caught on the way (a moon whose orbit divides the planet's orbit evenly is invisible to timing), the limits, and the count of Kepler planets worth screening. Links inside point at the files below. |
| [moons.py](moons.py) | The **generator**. `simulate(case)` returns a light curve plus the answer key. A moon leaves three signs: planet dips arriving early or late, dips getting longer or shorter, and a small extra dip of the moon's own. Also builds three no-moon controls: `none`, `neighbour` (another planet shifts the dips) and `spot` (a bright spot inside each dip). |
| [moon_screens.py](moon_screens.py) | The **three cheap screens**: timing scatter, duration scatter, and missing flux near the dip (stacked, or as one single extra dip). No moon is fitted. A star with fewer than 4 usable transits is *not measured*, which counts as a miss. |
| [moon_sensitivity.py](moon_sensitivity.py) | Runs the seeded grid (3 planets, 3 noise levels, moons of 0.5 to 4 Earth radii at 0.1, 0.25 and 0.4 of the Hill radius, 100 draws per cell; about 38,000 light curves, 2 minutes on 4 cores) and writes `tables/`. Order: answer key and its fingerprint first, cutoffs from planet-only fakes second, false-alarm check third, moon grading last. |
| [count_moon_targets.py](count_moon_targets.py) | Counts Kepler planets worth screening (period 100 days or more, 3.5 Earth radii or bigger, 4 or more transits, low star noise) from the NASA Exoplanet Archive. Result: 116 planets, 47 of them on quiet stars. |
| [test_moons.py](test_moons.py) | Tests that make the generator and screens fail on purpose where they should (wrong answer key, commensurate-orbit alias, "not measured" never counted as a pass). They import the DIPLO package as `transit`, so they run inside a DIPLO checkout, not from this folder. |
| `tables/` | Output tables, see below. |

### `tables/`
| File | What it holds |
|---|---|
| `density_0.8/`, `density_0.2/` | The same grid for normal rock-and-ice moons (mass = 0.8 x radius cubed, Earth units) and puffy moons (0.2 x; the claimed Kepler moons would be that light). |
| `*/recovery.csv` | Share of fake moons caught, per host planet, noise level, moon size and distance, with counts for each screen. |
| `*/thresholds.csv` | The moon size caught 50% and 90% of the time in each cell. |
| `*/cutoffs.csv` | Each screen's cutoff (set only from planet-only fakes) and its false-alarm check. |
| `*/controls.csv` | The neighbour-planet and starspot controls: which screens fire when there is no moon. |
| `*/answer_key.sha256` | Fingerprint of what was planted where, written before grading so the grade can't lean on the answer. |
| `kepler_target_count.csv` | Count of Kepler planets for several period, radius and noise cuts. |
| `kepler_target_count.source.txt` | Source and fetch time of that count (NASA Exoplanet Archive, 5 Dec 2026). |
| `kepler_targets_p100_r3.5_n100.csv` | The 47 quiet-star planets (period 100 days or more, 3.5 Earth radii or bigger, noise 100 ppm or lower). They are the stars used in every later step. |

## How to rerun
The code comes from the DIPLO toolkit (`tools/transit/moons.py` and `moon_screens.py`, `scripts/` in that repository, DIPLO PR 98). Put the modules in a DIPLO checkout, then `pip install numpy scipy pandas batman-package 'setuptools<81'` and `PYTHONPATH=tools python scripts/moon_sensitivity.py`. These copies are from the mirror at DIPLO 0.20.2 (`3bb3b4f`).
