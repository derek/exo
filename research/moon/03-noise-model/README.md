# 03 Noise model, masking and the real-star null (parts 3, 4 and 5)

**Result: the smallest moon the fit catches half the time is about 1.4 to 1.5 Earth radii (1.39 on 28 stars, 1.46 on 45), a one-Earth-radius moon is caught 10 to 11% of the time, false alarms are about 1.2%, and on real stars with nothing planted the fit fires on 1 of 46 (K00108.02, not a moon lead).** That limit is about the same as before the extra work: roughly 3% or more of the planet's mass. Nothing here is a moon claim; no real moon was searched for in these parts (that is [04-real-search](../04-real-search/)).

All three parts use the same 47 quiet-star Kepler planets as [02-kepler-sensitivity](../02-kepler-sensitivity/), the same planted fake moons and the same random draws, so results compare one-to-one.

## The story in three steps
1. **Part 3, a slow-noise model.** Kepler stars wander slowly (spots, granulation), and the fit treated every point as independent. A noise model measured from each star's own light curve works as a noise model (typical moon-free score 28 to 11.6) but barely moves sensitivity (50% at 1.47 against 1.58 Earth radii). A pooled cutoff rule brings false alarms to 1.0%. Result: inconclusive, leaning to "did not hold up". [reports/PART3.md](reports/PART3.md)
2. **Part 4, mask the other planets' transits.** Neighbour planets' dips were inflating the cutoff. Masking fixes the cutoff (9.7 times typical down to 2.1) but real stars with nothing planted now fire on 18 of 46. The sensitivity number (1.34) can't be trusted: upside-down copies of a star understate what real stars do. [reports/PART4.md](reports/PART4.md)
3. **Part 5, build the null from each star's own real transits.** Each real transit is fitted on its own and copied to moon-free times, so the planets' own transit-to-transit changes (timing off by tens of minutes in some stars) are in the null. That explains part 4's puzzle: fires drop from 18 to 1 of 46, the cutoff is 2.45 times typical, false alarms 1.19% (0.93 to 1.53%), and the catch of invisible half-Earth-radius moons falls from 3.7% to 1.5%. [reports/PART5.md](reports/PART5.md)

Caveat for part 5: the copied variation includes any real moon's effect on its planet, so a real moon on a star with large transit variation could hide. That makes the method conservative.

## Files
| Path | What it holds |
|---|---|
| [reports/PART3.md](reports/PART3.md) | Part 3 write-up (was the folder README): results, prediction check, deviations. |
| [reports/PART4.md](reports/PART4.md) | Part 4 write-up: masking, real-star floor. |
| [reports/PART5.md](reports/PART5.md) | Part 5 write-up: the real-star null, final sensitivity numbers. |
| [plans/PLAN.md](plans/PLAN.md), [PLAN2.md](plans/PLAN2.md), [PLAN3.md](plans/PLAN3.md) | The plans and predictions for parts 3, 4 and 5, written before each run. Verbatim; don't edit. |
| `hashes/FROZEN_SHA256_part3.txt`, `_part4.txt`, `_part5.txt` | SHA-256 of each plan (and inputs) at the time it was frozen. Check them all with `python tools/verify_frozen.py` (run from `research/moon/`); the hash files still name the original paths. |
| [provenance.json](provenance.json) | Part 3 run record: machine, package versions, input hashes. |
| [lightcurves_manifest.csv](lightcurves_manifest.csv) | Name, size and SHA-256 of the 47 processed Kepler light curves (`<KOI>.npz`: `t` time in BKJD-2167, `f` flux over quarter median). **Not committed (29 MB).** Recreate with `scripts/fetch_direct.py`, then check against the manifest. |
| `scripts/` | See below. |
| `data/` | Part 3 results (below). |
| `data4/` | Part 4 results, same layout as `data/` for the 17 multi-planet stars: `SUMMARY.txt`, `false_alarms.csv`, `recovery.csv`, `thresholds.csv`, `per_star.csv`, `graded_cases.csv.gz`, `grade_stdout.txt`, `raw_per_star_masked17.tar.gz`. |
| `data5/` | Part 5 results (below). |
| `modal/` | Running part 5 on Modal (a cloud service): `realnull_app.py` runs one star per container, `ctl.py` starts, checks and cancels runs, `stars.txt` the star list, `calls.json` the call ids of the actual run. |

### `scripts/`
| File | What it does |
|---|---|
| `fetch_direct.py` | Downloads each star's Kepler long-cadence files from archive.stsci.edu by KIC number (AWS copy as a fallback) and writes the processed `.npz` curve. Same steps as the DIPLO reader: PDCSAP flux over quarter median, quality 0, bright 5-sigma clip. |
| `moonfit2.py` | The part 3 fit: planet-plus-moon with the slow-noise model (noise memory measured from the star's own curve). |
| `moonfit3.py` | `moonfit2.py` plus masking: other known planets' transits get zero weight. |
| `s01_star.py`, `s02_grade.py` | Part 3: run one star (real, upside-down nulls, planted moons); then cutoffs, out-of-sample false alarms and grading. |
| `s03_explore.py` | The post-hoc single-planet versus multi-planet split (labelled exploratory). |
| `s04_masked.py`, `s05_grade.py` | Part 4: the same two steps with masking. |
| `s06_realnull.py`, `s07_grade.py` | Part 5: the real-star null for one star; then grading part 4's cases against it. |
| `acflook.py`, `devlook.py` | Development helpers (noise memory, development-star checks). |
| `neighbours_all.csv` | Every other known planet (KOI) of each of the 47 stars, from the NASA Exoplanet Archive, used for masking. |

### `data/` (part 3)
| File | What it holds |
|---|---|
| `SUMMARY.txt` | Plain-text result summary. |
| `per_star.csv` | One row per star: period, size, mass guess, noise, transit count and the scores for each fit variant. |
| `recovery.csv`, `thresholds.csv` | Share of planted moons caught, and the sizes caught 50% and 90% of the time, for each fit, cutoff rule and star group. |
| `false_alarms.csv` | Out-of-sample false-alarm rates for each fit and cutoff rule. |
| `graded_cases.csv.gz` | Every planted-moon case with its outcome. |
| `raw_per_star.tar.gz`, `dev_runs_seed9307.tar.gz` | Raw per-star results; and the 8 development-star runs used to build the noise model (different random seed 9307). |
| `grade_stdout.txt` | Console output of the grading run. |
| `neighbours_all.csv` | Neighbour-planet list (same as in `scripts/`). |
| `EXPLORATORY_single_planet_stars.txt` | The post-hoc single versus multi-planet split. A lead, not a result. |

### `data5/` (part 5)
| File | What it holds |
|---|---|
| `SUMMARY.txt`, `SUMMARY_part5.txt` | Result summaries. |
| `per_star_real_null.csv` | Per star: typical score under the upside-down null (C), the real-star null (R1), the stress-test null (R2), the real-star score (A), the ratio, and the spread in individually fitted transit times in minutes. |
| `arm_A_scores_over_typical.csv` | Each star's real score divided by its typical null score. |
| `false_alarms.csv`, `recovery.csv` | Part 5 false alarms and catch rates for each null. |
| `raw_json/` | The 47 raw per-star results from Modal. |
| `pilot_local/` | The 8-star local pilot run done first. No script changes after it. |

## How to rerun
Python 3.13, `pip install diplo==0.20.1` (for the generator), then roughly: `python scripts/fetch_direct.py lightcurves/`, `python scripts/s01_star.py <KOI> out 307 red_own,red_cat` per star, `python scripts/s02_grade.py ...` (see each script's docstring and the end of PART3.md). Scripts read paths from `NM_LC` (light curves), `NM_NBR` (`neighbours_all.csv`) and `TT_SEARCHES` (a checkout of the transit-trials `searches/` folder, here [../02-kepler-sensitivity](../02-kepler-sensitivity/)); `fetch_direct.py` and `acflook.py` have the paths hard-coded and need editing. Part 5 on Modal: `modal deploy modal/realnull_app.py`, then `python modal/ctl.py start|status|cancel <run>` (about 3.9 container-hours, about $0.40; one star matched the local run to 1e-12).
