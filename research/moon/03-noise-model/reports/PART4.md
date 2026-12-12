# Moon prep, part 4: mask the other planets' transits

**Result: masking fixed the cutoff but exposed a bigger problem, so I cannot report a trustworthy new "smallest moon" number. The pooled cutoff fell from 9.7 to 2.1 times a star's typical moon-free score and false alarms on upside-down nulls stayed at 1.07%. But on the real stars with nothing planted, the fit now fires on 18 of 46 (it was 8), and on the stars it calls clean it "catches" half-Earth-radius moons 4-6% of the time against 1% on the nulls. Real Kepler stars score well above anything the upside-down copies produce, so cutoffs set on the copies are too lax for real stars, and the catch rates below carry a floor of about 3.5%.** Run 10 Dec 2026, 10:29-10:51 AM Pacific, 4 local cores, only the 17 multi-planet stars re-run (the other 30 have nothing to mask and keep their part-3 numbers). Plan and predictions were frozen first ([PLAN2.md](PLAN2.md), `FROZEN_SHA256_part4.txt`). Written by Claude (`claude-sonnet-5-5`). No real moon searched for; Kepler-1625b and 1708b not touched; nothing in the repository (GitHub pause).

## What changed
The other known planets of each of the 17 stars (every KOI of the same star, NASA Exoplanet Archive, fetched 10 Dec 2026) get zero weight inside their own transits, in the noise measurement, the flattening and the fit, for real, upside-down and planted curves alike. Fit = noise model + catalogue shape (`mask_cat`; the own-shape option was dropped after part 3). Same stars, same draws (checked case by case), same planted moons. Scripts: `scripts/moonfit3.py`, `s04_masked.py`, `s05_grade.py`; results in `data4/`.

## Results (rule: pooled score over the star's typical score; four-fold out-of-sample)
- **Masking works as masking.** Chi-squared per point 0.85-1.25 for 44 of 47 stars (was 43). K00119.02 moved from 1.82 to 0.98. Typical moon-free score 11.6.
- **Cutoff 2.14 times typical** (part 3: 9.66). Out-of-sample false alarms on upside-down nulls: **1.07%** (57 of 5,328; 0.8-1.4%). False alarms are spread over 20 stars (part 3: 9), the five worst hold 31 of 54 (57%; part 3: 44 of 54).
- **Real stars, nothing planted: the fit fires on 18 of 46 measured** (part 3: 8): K01271.01, K00372.01, K00351.02, K00139.01, K03791.02, K03683.01, K01783.02, K00075.01, K00108.02, K03678.01, K01574.02, K01574.01, K03681.01, K00119.02, K00089.02, K01783.01, K03680.01, K04367.01. Their real-data scores run from 2.3 to 457 times the star's typical null score (median over all 46 stars 1.6; 38% of stars above the cutoff, against 1% of nulls). Nine of the 18 are single-planet stars, so this is not the neighbours.
- **Catch rates on the 15 stars clean for old fit, masked fit and screens (0.25 Hill radius)**: 50% size **1.34 Earth radii** (old fit and screens: above 2.5 on these 15, because the old cutoff on this set is far higher). Caught: 0.5 Re 4% (4 of 90), 0.75 Re 6%, 1.0 Re 17% (15 of 90; 10-26%), 1.25 Re 42% (28 of 66), 1.5 Re 64% (27 of 42; 49-77%), 1.75 Re 58% (7 of 12). 51 of 189 cases at 1-2 Re are caught by the masked fit and not the old one, none the other way round.
- **That is a floor, not a gain**: over all clean stars, moons of 0.5-0.75 Earth radii (invisible in principle) are "caught" 3.5% of the time (37 of 1,044) against 1.0% on the nulls. So real stars carry extra signal that the planted-curve nulls do not, and the first ~3.5 points of every catch rate are not moons. Even so, the shape of the curve rises faster than the floor from 1.25 Re up.

## Prediction check
1. Chi-squared per point in range for at least 15 of 17 multi-planet stars: **held** (16).
2. Pooled cutoff under 5: **held** (2.14).
3. False alarms 0.6-1.6%: **held** (1.07%). Five worst stars hold under half: **missed** (57%).
4. 50% size 1.30-1.45 Earth radii, at least 0.15 under the old fit: **numerically held (1.34), but I do not trust it**: the stars were selected as clean on one arm-A draw each, the old fit's number on this set is above 2.5, and there is a floor of about 3.5%. The 17 multi-planet stars alone: 1.11 (4 stars only).
5. One Earth radius caught under 12%: **missed** (17%).
6. Arm A fires on at most 5 stars: **missed** (18).

## What this means
- Neighbour masking was the right clean-up (it removed the main cause of inflated cutoffs, 1% null false alarms with a cutoff of 2.1 instead of 9.7), but sensitivity numbers from this method cannot be quoted yet. The honest bounds are: part 3 (1.47 Earth radii, cutoffs too lax for some stars and too strict for others) and this run (1.34, with a real-star floor of about 3.5%). The practical limit stays around **1.3 to 1.5 Earth radii, about 3% or more of the planet's mass**, and nothing here moves it clearly.
- The new finding is why: **upside-down nulls understate what real Kepler stars do.** The nulls plant a perfect catalogue planet into upside-down data; real stars add the real planet's own deviations (shape mismatch, transit timing changes, real features near transits). A fit sensitive enough to see 1.3 Earth-radius moons also fires on these. Every moon claim made from Kepler alone has to beat this floor, and no cutoff set on upside-down copies can.
- Suggested next step, only if you want to continue: build the null from the real star, not from its upside-down copy: take the star's own transits (fitted individually, real timing and shape variations), shuffle or shift them to moon-free test times, and set the cutoff from real-star scores. That is a bigger change than masking (about a day of building and a CPU-day of runs) and I would not start it without your go.

## Caveats
- Masked windows: skipped if over 40% of the moon-search stretch is masked; a neighbour near resonance can still tug the target's timing (not modelled).
- 17 multi-planet stars use mask width 0.75 x neighbour duration + 0.05 d; not tuned. One development star (K00119.02, seed 9307) was looked at before freezing.
- The "clean at arm A" selection uses one real-data score per star and is a coarse filter; 28 of 47 stars pass for the masked fit.
- Counts above 1.75 Earth radii rest on 6 stars or fewer (mass cap).
- Plan time stamp corrected from 10:45 to 10:29 AM a minute after the run began (wording only).
