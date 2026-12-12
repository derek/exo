# Moon prep, part 5: a null made from each star's own real transits (plan and predictions, written before any run)

Written 11 Dec 2026, about 7:45 PM Pacific, by Claude (`claude-sonnet-5-5`), after [PART4.md](PART4.md). Derek said yes to this step ("yes", 7:37 PM, after asking for it to run on Modal). No real moon search; Kepler-1625b and 1708b not touched; nothing in the repository (GitHub pause).

## Why
Part 4: with nothing planted, the fit fires on 18 of 46 real stars, but on only 1% of upside-down copies. Upside-down copies carry a perfect catalogue planet; real stars carry the real planet's own timing and depth changes from one transit to the next. A cutoff set on the copies is too lax for real stars, and every catch rate carries a floor of about 3.5%.

## What changes (nothing else)
The fit is the part-4 fit (`moonfit3.py`: slow-noise model, catalogue planet shape, other known planets masked, `mask_cat`). Only the null changes. A "real-star null" case is the star's own **right-side-up** light curve with a planet-only dip put in at moon-free times (the same four offset bands, 0.15-0.85 of an orbit, 120 draws per star, new seed 308) whose transit-to-transit variation is copied from the star's own real transits. Two builds, same offsets, same fit, same cutoff rule:
- **R1 (primary, frozen as the one the verdict rests on): individual-fit dips.** Each real transit is fitted on its own (catalogue shape; free: time shift, depth scale, duration scale, straight baseline). Each fitted dip, with its own time shift, depth and duration, is multiplied into the star's real curve at the shifted time. No noise is copied, only the planet's own variation. Caveat: each individual fit also absorbs some noise, so the copied variation is the real variation plus measurement scatter (a little too strong for faint transits). The fitted values are saved so this can be checked.
- **R2 (stress test, not the verdict): copied windows.** The observed flattened window around each real transit (points inside other planets' transits set to 1) is multiplied into the real curve at the shifted time. This copies everything real, including its noise, so the noise is doubled inside the window and R2 should be stricter than R1.
Cutoff rule as part 3-4 (pooled score over the star's own typical null score, 99th percentile over all stars; four-fold out-of-sample false alarms). The planted-moon cases (arm B) and the real-star arm A are **not re-run**: their part-4 scores (`data4/`, 30 single-planet stars from `data/`) are graded against the new cutoff. Also reported: the same table with the part-4 cutoff, and with each of R1 and R2.

## Cost and rules
Local pilot on 8 stars first (K00089.02, K00179.02, K00289.02, K00351.02, K01375.01, K01431.01, K03683.01, K07735.01; chosen for a mix of fired / not fired and multi / single, plus short run time); stop and report. Then the 47 stars on Modal, one star per container, after one star has been timed there. The pilot only tests that the scripts work and that scores look sane; no cutoff, no catch rate and no prediction below is read off the pilot. Script hashes are frozen after the pilot (changes made because of the pilot are listed in the report) and before the 47-star run.

## PREDICTIONS (for the 47-star run, R1)
1. The pooled cutoff (times each star's typical null score) rises from 2.14 (part 4) to **above 3.5**.
2. Out-of-sample false alarms on the R1 nulls: 0.6-1.6% (this is by construction, but the spread over stars is not: the five worst stars hold under half).
3. Arm A (real star, nothing planted) fires on **at most 9 of the 46** measured stars (18 under the part-4 cutoff). More than 12 would mean the extra signal is not planet variation (stellar or instrument effects, or real moons).
4. Moons of 0.5-0.75 Earth radii (invisible in principle), over all clean stars: caught **at most 1.5%** of the time (3.5% in part 4).
5. 50% size (0.25 Hill radius, stars clean under the new cutoff, paired with the same stars graded under the part-4 cutoff): **1.45-1.9** Earth radii (1.34 in part 4, which I did not trust). Held up only if the one-Earth-radius catch rate on those stars is under 12% and the 50% size is above the part-4 value.
6. R2 cutoff at least as high as R1's.

## What a result cannot say
Nothing about whether any star has a moon: a star that fires under the new cutoff is a lead only. R1 cannot see variation that the catalogue-shape fit with a time shift per transit would never produce; if arm A still fires on many stars after R1, the cause is something else.
