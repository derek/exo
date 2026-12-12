# Part 8: the same real search on 64 more stars at period 60 days or more

**Result: the frozen moon fit fired on none of the 62 stars it could measure (2 could not be measured). Nothing found; no follow-up.** Run 11 Dec 2026, about 10:22 PM Pacific, on Modal (64 containers, 2 cores each); plan and predictions frozen first ([plans/PLAN6.md](plans/PLAN6.md), `hashes/FROZEN_SHA256_part8.txt`). Written by Claude (`claude-sonnet-5-5`).

## What was done
Exactly the part-6 procedure (`scripts/s08_fresh.py`, frozen fit, cutoff 2.45 times each star's own median real-star null, 120 nulls per star) on the 64 stars that pass the same rule as part 6 except for period 60 days or more instead of 100: not a false positive, 3.5 Earth radii or more, 4 or more transits, not in any earlier group (confirmed or candidate mix in `group60/candidates60.csv`). Kepler files from archive.stsci.edu. Files: `data8/` (SUMMARY.txt, per_star.csv, raw_json/), `scripts/s09_grade60.py`.

## Results
- **Measured 62 of 64.** Unmeasured (never a pass): K02167.03 and K02672.01 (no valid real-star score).
- **Fired: 0 of 62** (48 stars at 150 ppm or lower by my noise measure, 14 above; none fired). 95% range for the true fire rate: under 3/62, about 5%.
- 0.44% of 7,265 null draws sit above the cutoff (part 6: 0.50%): the frozen cutoff is a little conservative here too.
- Closest: K07634.01 at 2.37 times its typical score (a very noisy star, about 610 ppm by my measure, only 4 transits; its best "moon" would be 7.6 Earth radii with a mass ratio of 0.09, which is not a physical moon), then K06753.01 at 1.81, K02696.01 at 1.38. All under 2.45, so none gets the follow-up gates.

## Prediction check
At least 50 measurable: **held** (62). At most 3 fires: **held** (0).

## What it means, and cannot say
No moon-sized signal in these stars either. The planted-moon test was not run on this group. Shorter periods mean a smaller stable zone for a moon and smaller timing effects, so these stars are probably less sensitive than the 74 of part 7 (not measured). With part 6, the search covers 136 measured fresh stars with no star above the cutoff. Combined, that is "no fires", not "no moons".
