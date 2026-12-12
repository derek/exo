# Moon prep, part 4: mask the other planets' transits (plan and predictions, written before the run)

Written 10 Dec 2026, about 10:29 AM Pacific, by Claude (`claude-sonnet-5-5`), after [README.md](README.md) (part 3) and before this run. Derek: "Go for it" (10:26 AM) to the masking step.

## Why
Part 3 found that the pooled cutoff is set by a few stars with other known transiting planets: those planets' dips fall in some moon-free test windows and look like moons. Cutoff 41x the typical score for the 17 multi-planet stars against 3.6x for the 30 single-planet stars (that split was found after seeing the results, so a lead).

## What changes (nothing else)
- The 17 stars with another KOI are re-run. Their other planets (all KOIs of the same star in NASA's cumulative table, any disposition, fetched 10 Dec 2026 from exoplanetarchive.ipac.caltech.edu, `neighbours_all.csv`) have their transits given **zero weight**: points within 0.75 x the neighbour's duration + 0.05 d of its transit centre, in the noise measurement, the per-window straight-line flattening and the fit. A window is skipped if more than 40% of its moon-search stretch is masked. The same mask goes on real, upside-down and planted curves.
- The 30 single-planet stars have nothing to mask, so their part-3 numbers (`red_cat`, no own shape) stand unchanged.
- Fit: noise model + catalogue planet shape (`mask_cat`; own shape dropped, it did not help). Same stars, same draws (seed 307), same planted moons as parts 1-3; draws are checked against TTS-0307 one by one. `moonfit3.py` is `moonfit2.py` plus the mask.
- Grading as part 3: pooled score-over-star-typical cutoff over all 47 stars (30 old + 17 new), four-fold out-of-sample false alarms, paired comparison with the old fit and the screens. Also reported without masking (`red_cat`, part 3) so the effect of the mask alone is visible.
- One development test on one star (K00119.02, seed 9307): typical moon-free score 48 -> 13, chi-squared per point 2.07 -> 0.99. Nothing else tuned.

## PREDICTIONS
1. Chi-squared per point of the planet-only fit is within 0.85-1.25 for at least 15 of the 17 multi-planet stars.
2. The pooled cutoff (times the star's typical score) over all 47 falls from 9.7 to **under 5**.
3. Out-of-sample false alarms 0.6-1.6%, and the five stars with most false alarms hold **under half** of them (part 3: 44 of 54).
4. 50% size at 0.25 Hill radius, stars clean for old fit, masked fit and screens: **1.30-1.45** Earth radii (old fit 1.58 on the same cutoff rule; part 3 noise model 1.45-1.47). *Held up* if at least 0.15 smaller than the old fit; *did not hold up* if within 0.05 of the part-3 noise model or worse. The 17 multi-planet stars alone reach half caught below 2.0 Earth radii at 0.25 Hill (part 3: above 2).
5. One-Earth-radius moon caught under 12%, and still no 90% for any moon these planets can hold.
6. Arm A fires on at most 5 of the 46 measured stars (part 3: 8).

## What a result cannot say
Nothing about whether any star has a moon. A mask hides a neighbour's dip; it does not model neighbour timing changes (a neighbour near resonance tugging the target's timing can still look like a moon).
