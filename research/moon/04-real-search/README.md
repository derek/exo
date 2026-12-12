# 04 The first real moon search (fresh Kepler stars)

**Result: the frozen moon fit fired on none of the 74 fresh Kepler stars it could measure (3 could not be measured). That is a "nothing found" result. It says no star here shows a moon-sized timing or dip signal above the cutoff, and nothing about whether moons exist: the fit cannot see moons below about 1.4 to 1.5 Earth radii, and on these fainter stars it is worse.** A follow-up with planted fake moons on the same 74 stars catches 2.0% of 1-Earth-radius moons, 14% at 1.5, 27% at 1.75 and 37% at 2.0; 50% is not reached up to 2.5 Earth radii. A second group of 64 stars (period 60 days or more) was run the same way: **0 of 62 measurable stars fired** (2 not measurable). Together that is 136 measured fresh stars with nothing above the cutoff.

Runs 11-12 Dec 2026 on Modal (one container per star, about 4 container-hours, about $0.40-0.50 for the first run). The fit and cutoff are the part-5 ones from [../03-noise-model](../03-noise-model/), unchanged; the cutoff is 2.45 times each star's own typical null score. Plans and predictions were frozen first.

## What was done, step by step
1. **Part 6, the search ([plans/PLAN4.md](plans/PLAN4.md), [reports/REPORT.md](reports/REPORT.md)).** 77 Kepler planets and candidates never used for tuning (32 confirmed, 45 candidates; period 100 days or more, 3.5 Earth radii or bigger, 4 or more transits; the 47 earlier stars, Kepler-1625b and Kepler-1708b left out). The earlier noise cut (100 ppm or lower) was dropped because it leaves only 7 fresh stars. Measured 74; unmeasured K02076.02 (no valid real-star score), K04091.01 (16 valid nulls) and K08109.01 (0 valid nulls); unmeasured is never a pass. Fired: 0 of 74. Closest: K01070.02 at 2.18 times its typical score, K01772.01 at 2.15 (an unusually noisy fit), K08193.01 at 1.74, all under the 2.45 cutoff. Only prediction missed: 0.50% of null draws sat above the cutoff, a little under the expected 0.6-2.0%.
2. **Step 1, a close look at K00108.02 ([reports/STEP1_K00108.02.md](reports/STEP1_K00108.02.md)).** The one star the fit still fired on in part 5. Its transit times wander by about 20 minutes (about 7 times normal measurement noise); the known inner planet shifts them by under 0.5 minute; the "moon" the fit asks for would be about 2.7 times as dense as Earth. **Not a moon lead: unexplained timing scatter** (Unconfirmed signal at most, and a note about an already-known planet).
3. **Part 7, how small a moon could this search see ([plans/PLAN5.md](plans/PLAN5.md), [data7/SUMMARY.txt](data7/SUMMARY.txt)).** Fake moons planted into each of the 74 measured stars' real light curves (0.75 to 2.5 Earth radii, 0.25 Hill radius, 8 draws each, new seed 309), graded against the same frozen cutoff. Catch rates with 95% ranges: 0.75 Re 0.5% (0-1%), 1.0 Re 2.0% (1-4%), 1.25 Re 6.9% (5-10%), 1.5 Re 14% (11-18%), 1.75 Re 27% (23-33%), 2.0 Re 37% (31-43%). Quiet stars (noise 150 ppm or lower, 51 stars) do better than noisy ones (23 stars): 34% against 15% at 1.75 Re. Counts at 2 Re and up rest on few stars heavy enough to hold such a moon. *Write-up: [reports/PART7.md](reports/PART7.md). Against the plan's predictions: 1 Re catch under 10% held; 0.75 Re at most 3% held; "50% size 1.6-2.3" missed (50% is not reached up to 2.5); the quiet-versus-noisy prediction could not be tested as worded (the direction held).* The earlier 1.4-1.5 limit was for quiet stars; these fainter stars are worse, so part 6's "nothing fired" rules out only moons of about 2 Earth radii and up, and even those are missed more than half the time.
4. **Part 8, the same search on 64 more stars at period 60 days or more ([plans/PLAN6.md](plans/PLAN6.md), [reports/PART8.md](reports/PART8.md)).** Same frozen fit and cutoff, reported separately because shorter periods mean a smaller stable moon zone. Measured 62 of 64 (K02167.03 and K02672.01 have no valid real-star score; unmeasured is never a pass). **Fired: 0 of 62.** Closest K07634.01 at 2.37 times typical (very noisy, 4 transits, its best "moon" is not physical), under the 2.45 cutoff. 0.44% of null draws above the cutoff. Predictions (at least 50 measurable, at most 3 fires) held. No planted-moon test was run on this group.

What it cannot say: moons smaller than the limit, moons on stars whose own transit times vary a lot (the real-star null copies a real moon's effect into the null and hides it), and moons beyond what one circular-orbit fit can describe. Any moon signal from Kepler alone is capped at Weak candidate.

## Files
| Path | What it holds |
|---|---|
| `plans/PLAN4.md`, `PLAN5.md`, `PLAN6.md` | Plans and predictions for parts 6, 7 and 8, written before each run. Verbatim; don't edit. |
| `hashes/FROZEN_SHA256_part6.txt`, `_part7.txt`, `_part8.txt` | Fingerprints of each plan and the scripts and inputs frozen with it. Check with `python ../tools/verify_frozen.py`. |
| `reports/REPORT.md` | Write-up of part 6 (the search). |
| `reports/PART7.md` | Write-up of part 7 (planted-moon catch rates on the 74 stars). |
| `reports/PART8.md` | Write-up of part 8 (the 64-star group at period 60 days or more). |
| `reports/STEP1_K00108.02.md` | Write-up of the K00108.02 timing check. |
| `data6/` | Part 6 results: `SUMMARY.txt`; `per_star.csv` (per star: period, noise, transit count, real-star score `A`, median null score, ratio, measured, fired, neighbours); `raw_json/` (the 77 raw per-star results). |
| `data7/` | Part 7 results: `SUMMARY.txt` (catch rates overall, quiet, noisy); `planted_cases.csv` (every planted moon: star, size, mass ratio, noise, score ratio `z`, valid, caught); `raw_json/` (raw per-star results). |
| `data8/` | Part 8 results: `SUMMARY.txt`; `per_star.csv` (same columns as `data6/per_star.csv`); `cand_cdpp60.csv` (the 64 stars with my noise estimate); `raw_json/` (the 64 raw per-star results). |
| `group60/` | Part 8 inputs: `candidates60.csv` and `koi_inputs_g60.csv` (the 64 stars), `neighbours60.csv` and `neighbours_fresh_g60.csv` (their other known planets, for masking). |
| `inputs/cumulative.csv` | NASA Exoplanet Archive KOI table as fetched (`cumulative.fetched_utc` gives the time). Source of every list below. |
| `inputs/candidates_all.csv`, `cand_cdpp.csv` | All candidates passing the period, size and transit cuts; the same with my own 6-hour noise estimate (`my_cdpp`) added. |
| `inputs/old_cdpp.csv` | The earlier 47 stars with the same noise estimate (used to check it against the archive's value). |
| `inputs/stars_fresh.csv`, `stars_fresh.txt`, `koi_inputs_fresh77.csv` | The 77 fresh stars (table, name list and the exact input file the run used). |
| `inputs/neighbours_fresh.csv` | The other known planets of those stars, for masking. |
| `inputs/stars_measured74.txt`, `stars_g60.txt` | The 74 measured stars (the part 7 list) and the 64 stars of part 8. |
| `lightcurves_manifest.csv` | Name, size and SHA-256 of the 141 processed light curves (77 of part 6 under group `fresh77`, 64 of part 8 under `period60_64`). **Not committed (86 MB).** Recreate with `scripts/fetch_fresh.py`. |
| `scripts/` | See below. |
| `scripts_step1/` | The K00108.02 look: `look1.py` fits each transit alone and prints the transit-by-transit shifts; `look2.py` injects perfect planets at random times and refits as a noise check; `look3.py` prints the moon fit's best parameters and search grid; `look4.py` refits with the moon distance limited to a stable zone; `nbody.py` runs an N-body check of the inner planet's pull (needs `rebound`). They read from the part 5 folder and have the paths of the machine they ran on. |
| `modal/` | Modal apps and controllers: `fresh_app.py`/`ctl.py` (part 6), `planted_app.py`/`ctl_planted.py` (part 7), `g60_app.py`/`ctl_g60.py` (part 8); `calls*.json` are the call ids of the actual runs. |

### `scripts/`
| File | What it does |
|---|---|
| `fetch_fresh.py` | Downloads each star's Kepler files from archive.stsci.edu by KIC number (AWS fallback) and writes the processed curve. Set `CAND` to the candidate CSV. |
| `cdpp.py` | My own 6-hour noise estimate for a light curve (the archive's value is missing for some stars). |
| `s08_fresh.py` | One star: the real star with the frozen fit, plus 120 real-star null draws (seed 308). |
| `s09_grade.py` | Grades part 6: cutoff per star, who fired, who was unmeasured. |
| `s10_planted.py` | One star: planted moons into the real curve with the frozen fit (seed 309). |
| `s11_grade_planted.py` | Grades part 7: catch rates with 95% ranges, 50% size, split by noise. |
| `s09_grade60.py` | Grades part 8: the same as `s09_grade.py` on `data8/` (reads `group60/cand_cdpp60.csv`; paths are those of the machine it ran on). |

The fit itself lives in [../03-noise-model/scripts](../03-noise-model/scripts/) (`moonfit2.py`, `moonfit3.py`, `s04_masked.py`, `s06_realnull.py`); it was not copied again here.
