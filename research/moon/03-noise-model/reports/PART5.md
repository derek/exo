# Moon prep, part 5: a null built from each star's own real transits

**Result: the extra signal on real stars is explained by the planets' own transit-to-transit changes, and with a null that includes them the fit fires on 1 of 46 real stars with nothing planted (18 of 46 before). The smallest moon the fit catches half the time is about 1.4 to 1.5 Earth radii (1.39 on 28 stars, 1.46 on 45), a one-Earth-radius moon is caught 10 to 11% of the time, and the fake "catches" of moons too small to see fall from 3.7% to 1.5%. That is a number I can now trust to about that precision, and it is not better than part 3 (1.47): the limit stays near 1.4 to 1.5 Earth radii, about 3% or more of the planet's mass.** Plan and six predictions were frozen first ([PLAN3.md](PLAN3.md), `FROZEN_SHA256_part5.txt`). Run 11 Dec 2026, 8:06 to 8:21 PM Pacific: 47 stars on Modal, one container each; 8-star local pilot first, no script changes after it. Written by Claude (`claude-sonnet-5-5`). No real moon searched for; Kepler-1625b and 1708b not touched; nothing in any repository (GitHub pause).

## What was built
Same fit as part 4 (slow-noise model, catalogue planet shape, other known planets masked). Only the null changed: the star's own right-side-up light curve, with a planet-only dip placed at moon-free times (the same offset bands, 120 draws per star), whose variation from transit to transit is copied from the star's own real transits.
- **R1 (primary):** each real transit fitted on its own (time shift, depth scale, duration scale, baseline), each fitted dip copied to the shifted time. No noise is copied.
- **R2 (stress test):** the observed window around each real transit copied as it is, noise included, so the noise inside the window is doubled.
Planted-moon cases and the real-star arm A were not re-run; their part-4 scores are graded against each new cutoff. A Modal result for one star matched the local one to 1e-12. Files: `data5/` (SUMMARY.txt, false_alarms.csv, recovery.csv, per_star_real_null.csv, arm_A_scores_over_typical.csv, raw_json/ = the 47 raw results, pilot_local/); scripts `scripts/s06_realnull.py`, `s07_grade.py`, `modal/`.

## Results (R1 unless stated)
- **Cutoff 2.45 times a star's typical score** (part 4: 2.14). The typical moon-free score on real-star nulls is 16.9 against 11.6 on upside-down ones; 19 of 47 stars score more than twice as high (the real planet varies). Out-of-sample false alarms 1.19% (60 of 5,036; 0.93-1.53%); the five worst stars hold 36 of 60.
- **Arm A (real stars, nothing planted): fires on 1 of 46** (K00108.02, 3.6 times typical). Before: 18. The stars that fired most (K01271.01 457 times, K00139.01 95, K00372.01 140, K00351.02 137) score 1.1 to 1.9 times typical against the real-star null. Their own transits move by tens of minutes: the standard deviation of the individually fitted transit times is 115 min for K01271.01, 93 for K00351.02, 52 for K03791.02, 47 for K00139.01, 44 for K00372.01 (K01574.02: 184 min, but one of four transits).
- **Catch rates**, planted moons at 0.25 Hill radius, stars clean under both cutoffs (28 stars): 0.5 Re 0% (0/168), 0.75 Re 3% (5/168), **1 Re 11% (19/168; 7-17%)**, 1.25 Re 33% (45/138; 25-41%), **1.5 Re 64% (54/84; 54-74%)**, 1.75 Re 69% (25/36). 50% at **1.39 Earth radii** (same stars under the part-4 cutoff: 1.31). On the 45 stars clean under R1 alone: 50% at **1.46**, 1 Re 10% (27/270; 7-14%), 1.5 Re 54% (91/168). Counts at 2 Re and above rest on 2 to 3 stars (mass cap) and are not reliable.
- **The floor is mostly gone:** moons of 0.5-0.75 Re (invisible in principle), all separations, 28 clean stars: caught 1.49% of the time (15 of 1,008; 0.90-2.44%), against 3.67% with the part-4 cutoff.
- **R2 (stress test) is too strict to use:** cutoff 6.84, false alarms 1.65% but 75 of 83 in five stars, and nothing smaller than 1.5 Earth radii is caught. Copying the observed noise makes in-window noise larger than the noise model expects, so R2 sets the bar too high. It is reported, not relied on.

## Prediction check
1. Cutoff above 3.5: **missed** (2.45). The scores rose (typical 11.6 to 16.9), but the pooled cutoff in units of each star's own score barely moved.
2. False alarms 0.6-1.6%: **held** (1.19%). Five worst stars under half: **missed** (36 of 60).
3. Arm A on at most 9 of 46: **held** (1). Therefore the cause is planet variation, not stars or instrument (more than 12 would have said that).
4. Invisible moons caught at most 1.5%: **held, barely** (1.49%; the 95% range reaches 2.4%).
5. 50% size 1.45-1.9 and above part 4's 1.34; one-Earth-radius catch under 12%: **held** (1.46 on 45 stars, 10%; on the 28 paired stars 1.39 is just under the stated range, 11% for 1 Re).
6. R2 cutoff at least R1's: **held** (6.84).

## What it means, and what it cannot say
- **The part-4 puzzle is solved:** real stars fired because the real planets' transits change from one transit to the next (timing by tens of minutes in some stars, depth), and the upside-down copies had a perfect planet. Cutoffs now include that.
- **Sensitivity is about 1.4 to 1.5 Earth radii, and no better than part 3.** The honest statement: a moon this fit can see is about 1.4 Earth radii or larger at 0.25 Hill radius, i.e. roughly a few percent of its planet's mass and up, on stars with at least two usable transits; below about 1 Earth radius it is blind.
- **Important limit of the new null:** the copied variation includes any real moon's own effect on the planet's timing and depth. If a star did have a moon, R1 would copy that signal into its null and raise the bar, so a real moon on a star with large variation could hide. And each individual transit fit absorbs some noise, so the copied variation is a little stronger than the true one on faint transits. Both make R1 conservative. A star firing under R1 is a strong lead only; K00108.02 (3.6 times typical) is the only one, and it is not a claim (post hoc, one star, 8 transits, a neighbour planet in the system).
- No moon search was run, and none is proposed without Derek's go.

## Caveats
Same 47 stars, same planted moons and masks as part 4; the three part-4 development stars are still in. Arm A's selection of "clean" stars uses one real score per star. Mass cap: sizes above 1.8 Earth radii rest on very few stars. Modal cost not read from the Modal dashboard: 3.9 container-hours at 2 cores, estimated about $0.40.
