# Real moon search, part 6: the frozen fit on fresh Kepler stars (plan and predictions, written before the run)

Written 12 Dec 2026, about 4:55 AM UTC (8:55 PM Pacific, 11 Dec), by Claude (`claude-sonnet-5-5`). Derek said "Do it" to the coordinator's two-step plan (K00108.02 close look, then this run). Nothing is changed in the fit: it is the part-5 fit (`moonfit3.py`: slow-noise model, catalogue planet shape, other known planets of the star masked), cutoff **2.45 times the star's own typical (median) real-star-null score**, null R1 (the star's own right-side-up curve with its real planet's transit-to-transit variation copied to moon-free times, 120 draws, seed 308). Nothing in any repository (GitHub/GitLab pause); files here.

## Stars
NASA Exoplanet Archive cumulative KOI table (`cumulative.csv`, fetched time in `cumulative.fetched_utc`, sha256 in `FROZEN_SHA256_part6.txt`). Same rule as the earlier 47: not a false positive, period 100 d or more, planet radius 3.5 Earth radii or more, 4 or more transits. Removed: the 47 earlier stars (and any other planet of those stars), Kepler-1625b (K05084.01), Kepler-1708b (not a KOI; absent). Result: **77 stars** (32 confirmed, 45 candidates). The old rule also cut on 6-hour noise at most 100 ppm; that leaves only 7 fresh stars, so **the noise cut is dropped and results are reported by noise tier** (my own rough 6-hour noise, about 0.77 times the archive's CDPP figure on the old 47). A fainter, noisier star has a higher cutoff in absolute terms (it is the star's own null), so a fire there is still a fair fire; but the smallest moon it could show is larger. This is the one deviation from the old selection; it is stated up front. The coordinator hoped for a few hundred stars; the rule gives 77, and I did not loosen the period or size rule to get more.
Light curves: Kepler long-cadence PDCSAP, fetched by KIC from archive.stsci.edu (same reader steps as before: quality 0, quarter median, 5-sigma bright clip). Not sealed set F; no star used in earlier tuning.

## What is run, per star (Modal, one container each)
Arm A = the real star, nothing planted (the frozen fit's score). R1 = 120 nulls. Fires if A > 2.45 x median R1 null score. A star with fewer than 40 valid nulls, or with no valid A score, is **unmeasured**, never a pass. Also saved for each star (diagnostics, not used to decide a fire): the same fit with moons kept inside half the Hill radius (A_inner), the best-fit moon (mass ratio, radius, distance, period), and each real transit's own fitted time/depth/length.

## Follow-up gates for any fire (frozen now; the K00108.02 look is the template)
G1 timing scatter: the standard deviation of the individually fitted transit times must be above the 95th percentile of the same measure on 60 fake-perfect planets injected into the same star's data (else "noise").
G2 not explained by a known neighbour planet: N-body check where masses exist (K00108.02: the inner planet moves the outer one by under 0.5 minutes).
G3 A_inner (moons inside half the Hill radius) must still exceed the cutoff.
G4 the best-fit moon must be physically possible: its mass (mass ratio x the planet's rule mass) and radius must not need a density above about 1.5 times Earth's.
G5 not carried by one transit: dropping the worst-fitting transit must keep the score above half the cutoff.
All five pass and at least 3 usable transits: **Weak candidate** at most (Kepler-only cap), still "a moon-like signal", never a moon. Any gate fails: "unexplained timing scatter, not a moon lead". Quality tier rules from the project's tier ladder apply; nothing is named as a moon.

## PREDICTIONS (written before the run)
1. Measurable stars: at least 55 of 77.
2. Fires on at most 3 of the measurable stars (earlier real-star rate: 1 of 46). Five or more would mean the cutoff does not transfer to these fainter stars.
3. Each star's own R1 nulls above 2.45 x its median: 0.6-2.0% overall (the earlier 1.19%).
4. Fires after all five gates (a Weak candidate): none (my chance of at least one: about 5%).
5. Fire rate does not rise with noise tier (stars above 150 ppm of my noise measure fire no more often than the rest, within the ranges).
6. Cost under $3 on Modal (the earlier 47-star run: about $0.40; this run does half the nulls but adds arm A and the inner fit, roughly the same).

## What a result cannot say
A star that does not fire may still hold a moon below about 1.4-1.5 Earth radii, or one that the fit cannot see (the old limit applies to these stars only in the quiet ones; fainter stars are worse). Nothing here is a statement about moons in general: it is one fixed fit run once on 77 stars. A fire is a lead only; copied variation (R1) can hide a real moon on a high-variation star.
