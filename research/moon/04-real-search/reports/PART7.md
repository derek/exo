# Part 7: how small a moon could the 74-star search have seen?

**Result: not small. On these 74 fresh stars the frozen fit catches 2% of one-Earth-radius moons, 14% at 1.5 Earth radii, 27% at 1.75 and 37% at 2.0. It never reaches 50% for any moon size tested (up to 2.5 Earth radii). So "nothing fired" in part 6 rules out only large moons: roughly 2 Earth radii and up, and even those are missed more often than not.** Run 11 Dec 2026, about 10:19 PM Pacific, on Modal (74 containers); plan and predictions frozen first ([plans/PLAN5.md](plans/PLAN5.md), `hashes/FROZEN_SHA256_part7.txt`). Written by Claude (`claude-sonnet-5-5`).

## What was done
Moons planted into each measured star's real light curve (the real curve times the planet-with-moon over planet-alone ratio, with the other known planets' dips masked), at 0.25 of the Hill radius, radii 0.75, 1, 1.25, 1.5, 1.75, 2 and 2.5 Earth radii, 8 random draws each (new seed 309; a moon the planet is too light to hold is skipped). A moon is caught if the frozen fit's score exceeds 2.45 times the star's own median real-star-null score from part 6. 2,736 planted cases, all gradable. Files: `data7/` (SUMMARY.txt, planted_cases.csv, raw_json/), `scripts/s10_planted.py`, `scripts/s11_grade_planted.py`.

## Catch rates (95% range)
| Moon radius (Earth) | 0.75 | 1.0 | 1.25 | 1.5 | 1.75 | 2.0 | 2.5 |
|---|---|---|---|---|---|---|---|
| All 74 stars | 0.5% (0-1) | 2.0% (1-4) | 6.9% (5-10) | 14% (11-18) | 27% (23-33) | 37% (31-43) | 33% (24-42) |
| Stars that can hold such a moon | 74 | 74 | 58 | 50 | 41 | 32 | 13 |
| Quiet (noise 150 ppm or lower by my measure), 51 stars | 0.5% | 2.5% | 7.0% | 16% | 34% | 43% | 41% |
| Noisier, 23 stars | 0.5% | 1.1% | 6.6% | 9.2% | 15% | 25% | 20% |
Counts at 2 and 2.5 Earth radii rest on 32 and 13 stars (the planet must be heavy enough); 2.5 is not a meaningful step down from 2.0.

## Prediction check
1. 50% size 1.6-2.3 Earth radii: **missed**, 50% is not reached at all, up to 2.5. 2. One-Earth-radius catch under 10%: **held** (2.0%). 3. Quiet stars reach 50% at least 0.2 Earth radii smaller than noisy ones: **cannot be tested as worded** (neither group reaches 50%); the direction held at every size from 1.5 up (for example 34% against 15% at 1.75). 4. 0.75 Earth-radius moons at most 3%: **held** (0.5%).

## Why it is worse than the earlier 1.4-1.5
The earlier 47 stars were the quiet ones (noise at most 100 ppm by the archive's measure); these are fainter (most 13th to 16th magnitude), with fewer clean transits each. This is also a limit of the cutoff: it is set per star from its own nulls, so a noisy star's cutoff sits higher in absolute terms.

## What it means
Part 6's "nothing fired" now has a size: a moon of about 2 Earth radii or more around a heavy planet would still be missed about 6 times in 10 on these stars; a one-Earth-radius moon about 49 times in 50. The honest summary of the search is that it excludes almost nothing; it shows that the method does not false-alarm on 74 new stars (0.5% of nulls above the cutoff).

## Caveats
One fit, one circular-orbit moon at one distance (0.25 Hill radius), the catalogue planet shape, masses guessed from radius. Not run: other distances (0.10, 0.40) and moon density variants. Part 5's real-star null can hide a real moon on a star whose own transit times vary a lot, so real recovery would be somewhat worse than these planted numbers.
