# Real moon search on 77 fresh Kepler stars: nothing fired

**Result: the frozen moon fit fired on none of the 74 stars it could measure (3 could not be measured). That is a null result: it says only that no star here shows a moon-sized timing or dip signal above the fit's cutoff, and the fit cannot see moons below roughly 1.4 to 1.5 Earth radii (worse on the noisier stars).** Run 11 Dec 2026, 8:53 PM Pacific, on Modal, one container per star, about 4.1 container-hours (est. $0.4-0.5; not read from the dashboard). Plan and predictions frozen first ([PLAN4.md](PLAN4.md), `FROZEN_SHA256_part6.txt`). Written by Claude (`claude-sonnet-5-5`). No repository involved.

## What was run
The part-5 fit unchanged, cutoff 2.45 x each star's own typical null score, on 77 Kepler planets/candidates never used in tuning (32 confirmed, 45 candidates; period 100 d or more, 3.5 Earth radii or more, 4+ transits; the 47 earlier stars, Kepler-1625b and 1708b excluded). Light curves from archive.stsci.edu (no outage). The one deviation: the old noise cut (at most 100 ppm) was dropped, since it leaves only 7 fresh stars. Files: `data6/` (per_star.csv, SUMMARY.txt, raw_json/).

## Results
- **Measured 74 of 77. Unmeasured (never counted as a pass): K02076.02 (no valid real-star score), K04091.01 (16 valid nulls), K08109.01 (0 valid nulls; its light curve has flat stretches).**
- **Fired: 0 of 74** (51 stars with noise at or below 150 ppm by my measure, 0 fired; 23 above, 0 fired). For scale, the earlier real-star run fired on 1 of 46 and the nulls' false-alarm rate is about 1.2%, so a few chance fires were possible; none happened. With zero of 74 the 95% range for a true fire rate is under 5% (under 3/74).
- The frozen cutoff held on these stars' own nulls: 0.50% of 8,381 null draws sit above 2.45 x the star's typical score.
- Closest: K01070.02 2.18x, K01772.01 2.15x (an unusually noisy fit; its score is huge for both real and null), K08193.01 1.74x. All below the 2.45 cutoff, so none gets the follow-up gates. The median star scores 0.88 x typical.

## Prediction check
1. At least 55 measurable: **held** (74). 2. At most 3 fires: **held** (0). 3. Null draws above cutoff 0.6-2.0%: **missed, slightly low** (0.50%: the cutoff is a little conservative on these stars). 4. No Weak candidate: **held**. 5. Noisier stars fire no more: **held** (0 vs 0). 6. Cost under $3: **held**.

## What it means, and cannot say
No moon signal in this set. Not "no moons": the fit misses moons under about 1.4-1.5 Earth radii on quiet stars and larger on the noisy ones (this set is mostly fainter than the old 47; I did not measure its own catch rate, so the old limit is an assumption here), and R1 would hide a real moon on a star whose own transit times vary. K00108.02 (step 1) stays a non-moon timing scatter. Nothing to name, tier or flag for Zenodo. If Derek wants more: a catch-rate check on these 74 stars (plant moons, same frozen cutoff, a few more dollars) would turn "none fired" into a stated limit.
