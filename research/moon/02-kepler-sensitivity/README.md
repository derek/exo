# 02 Kepler sensitivity: fake moons planted in real Kepler stars

**Result.** On real Kepler light curves the search is clearly worse than in the simulation. In the first run (TTS-0306, cheap screens, 31 clean stars, moons at 0.25 of the Hill radius) one-Earth-radius moons are caught about 1 time in 15, 1.5 Earth radii about 1 in 3, 2 Earth radii about 7 in 10; half are caught at **1.7 Earth radii**. In the second run (TTS-0307) a fitted planet-plus-moon model catches half at **1.66** against 1.75 for the screens, a gain too small to call an improvement. Heavier planets make moons harder to see at a given size, not easier. Neither known answer, Kepler-1625b or Kepler-1708b, shows a moon in this fit, and for 1708b it could not have: a moon of the claimed size is caught only 8% of the time.

Both folders are verbatim copies from [derek/transit-trials](https://github.com/derek/transit-trials) (`searches/TTS-0306` and `TTS-0307`, commit `f90fc22`), each with its own README holding the full write-up, prediction check and caveats.

## Folders
| Folder | What it holds |
|---|---|
| [TTS-0306](TTS-0306/README.md) | Part 1: moons planted into 47 real Kepler stars (long-period giant planets on quiet stars), caught or not by the three cheap screens. Includes the controls (upside-down null false alarms 3.8% under the plan's cutoffs, 1.3% under the safer "V2" cutoffs). |
| [TTS-0307](TTS-0307/README.md) | Part 2: a fitted planet-plus-moon model on the same stars and the same planted moons, a second planet-mass guess, and the two held-out known answers (Kepler-1625b, Kepler-1708b), each used once. |

Each has the same layout:
| Path | What it holds |
|---|---|
| `README.md` | The write-up: result, tables, prediction check, caveats, how to rerun. |
| `provenance.json` | Machine, package versions, model id and input hashes for the run. |
| `scripts/` | The code. `s01_*` runs one star, `s02_grade.py` grades all stars; TTS-0307 adds `moonfit.py` (the fit, ~1.1 s per fit) and `s03_heldout.py` (Kepler-1625b and 1708b). |
| `data/koi_inputs.csv` (0306) | The 47 stars: Kepler object id, period, radius, depth, duration and star noise, from the NASA Exoplanet Archive. `koi_inputs.source.txt` says when it was fetched. |
| `data/raw_per_star.tar.gz` | The raw per-star results, one file per star. |
| `data/graded_cases*.csv.gz` | Every planted-moon case with its outcome (caught or not). |
| `data/recovery*.csv` | Share caught by moon size, with counts and 95% ranges. |
| `data/thresholds*.csv` | Moon size caught 50% and 90% of the time. |
| `data/per_star*.csv` | One row per star: transits, noise, whether it was measured, confounded or clean. |
| `data/SUMMARY*.txt` | Plain-text result summaries (`_V1`, `_V2` are the plan's cutoffs and the later safer ones). |
| `data/heldout_*.json/.csv`, `mass_rules_on_paper.csv`, `not_read.json` (0307) | The held-out checks, the two planet-mass rules compared, and stars that could not be read. |

Notes: the READMEs use TTS numbers (Transit Trials Search) and `Q-` hunt numbers from that project. The code reads the light curves from a cache; the 47 light curves are listed in [../03-noise-model/lightcurves_manifest.csv](../03-noise-model/lightcurves_manifest.csv).
