# Moon prep, part 3: a slow-noise model in the planet-plus-moon fit (plan and predictions, written before the full run)

Written 10 Dec 2026, about 7:45 AM Pacific, by Claude (`claude-fable-5-2`), before the full run on the 47 stars.
No search number yet: GitHub work is paused, so the number is to be reserved (`tools/tts_reserve.py`) when this moves into the repo.
Follows TTS-0306 (fake moons in 47 Kepler stars) and TTS-0307 (the first fitted planet-plus-moon model).

## In plain words
TTS-0307 found that the fitted planet-plus-moon model barely beat the cheap screens (half of planted moons caught at 1.66 Earth
radii against 1.75), and that the reason was Kepler's slow star noise: the fit treats every brightness point as independent,
but real stars wander slowly (spots, granulation), so even with no moon the fit "improves" by a score of 10 to 150.
This run changes three things and measures again **on the same 47 stars and the same planted moons**:
1. **A slow-noise model.** The star's own noise memory is measured from its light curve away from the transits, and the fit weighs
   the data with it (generalised least squares) instead of assuming independent points.
2. **The planet's shape from the star's own transits**, instead of the catalogue shape.
3. **Pooled cutoffs.** Each star's moon-free scores are divided by that star's typical moon-free score, all stars are pooled, and
   one cutoff is set at the pooled 1% level. With 120 moon-free draws a star, a per-star 1% cutoff sits on the largest one or two
   draws (which is why the old false-alarm rate was 2.2% instead of 1%); pooled, the 1% level rests on about 5,400 draws.

No real moon is searched for. Kepler-1625b and Kepler-1708b are **not touched** (they were used once in TTS-0307; nothing is tuned on them).

## Method (frozen now; `scripts/`)
**Stars, light curves, planted moons**: the 47 stars of TTS-0306/0307 and the same random draws as TTS-0307 (seed 307 per star: arm A, 120
upside-down nulls in four offset bands, moons of 0.5-2.5 Earth radii at 0.10/0.25/0.40 Hill radius, 6 draws a cell, rule planet mass).
The three-times-heavier arm of TTS-0307 is not repeated. Light curves are the same Kepler long-cadence files, fetched by KIC number
straight from archive.stsci.edu (`scripts/fetch_direct.py`; the DIPLO 0.20.1 reader's TIC look-up took 30 s a star today; one star
fetched both ways is identical point for point). The old fit is re-run on one star and matches TTS-0307's stored number to all digits.

**Noise model (`scripts/moonfit2.py`, `noise_model`)**. Per light curve, with the planet's real transit windows and the tested windows
cut out: divide by a running median as long as one fit window (3 to 12 days), drop points beyond 5 sigma on either side (the same for
right-side-up and upside-down data), measure the autocovariance out to one window length (at most 600 cadences), and fit it with white
noise plus non-negative amounts of (a) five plain slow components (memory 0.5 h to 2 days) and (b) 34 wave-like components (periods 6 h to
9 days, for spots turning with the star). Each component is a valid covariance, so the mix is one. The fit then uses the inverse of that
covariance over each transit's whole stretch (window plus baseline), with a straight line per transit marginalised inside it.
**Planet shape (`refit_planet`)**: radius ratio, impact parameter, a/R*, two limb-darkening numbers, a time offset and a drift are refitted
to the star's own transits (catalogue values as the start), and the moon templates use the refitted star crossing speed and limb darkening.
**Moon search**: the TTS-0307 grid search (`moonfit.fit`) unchanged: same orbit grid, same bounds (mass ratio at most 0.1, moon area at most a
quarter of the planet's). The statistic is the chi-squared gain over the planet-only fit, now in proper noise units.
**Variants run on every case**: `red_own` (noise model + own shape: the new method) and `red_cat` (noise model + catalogue shape), to see what
each change does. `white_cat` is TTS-0307's stored result.
**Cutoffs (`scripts/s02_grade.py`)**: primary = *pooled ratio*: score divided by the star's median upside-down score; one cutoff at the pooled
99th percentile. Also reported: per-star 99th percentile (TTS-0307's rule) and a pooled log location-and-spread rule. The false-alarm rate is
measured out of sample, four-fold by offset band (star medians and the pooled cutoff from three bands, checked on the fourth).
The same three rules are applied to TTS-0307's stored scores, so old and new are compared like for like. A star whose own arm A fires is
*confounded* and counted as not measured, as before. Real and upside-down data go through identical steps.

**Development (what was looked at before freezing)**: 8 of the 47 stars (every eighth of the input list, two offsets), with *different* random
draws (seed 9307), 40 nulls and 2 moons a cell. Two versions of the noise model were tried there: plain slow components only (left two stars with
chi-squared per point above 2: one fast-spinning spotted star, one with a neighbour planet's dips in the windows), then with the wave-like components
(the spotted star fell to 0.95). Nothing else was tuned. The full run re-uses the stars but not those draws; the 8 development stars are flagged
in the results so the other 39 can be read alone.

## PREDICTIONS (written before the full run)
1. **Moon-free scores fall.** The median over stars of the typical upside-down score falls from 28 (TTS-0307, stored) to **under 18**, and the
   chi-squared per point of the planet-only fit is between 0.85 and 1.25 for at least 40 of 47 stars.
2. **Smaller moons.** On the stars clean for old fit, new fit and screens, at 0.25 Hill radius, the size caught half the time falls from 1.66 to
   **1.25-1.5 Earth radii**; a one-Earth-radius moon is caught **12-30%** of the time (was 6%). *Held up* if the 50% size is at least 0.2 Earth radii
   smaller than the old fit's under the same cutoff rule; *did not hold up* if the gain is under 0.1; between is *inconclusive*.
3. **False alarms.** Out of sample, the pooled-ratio cutoff gives **0.6-1.6%** for the new fit (aim 1%); the per-star rule stays near 2%.
4. **Arm A.** The new fit fires on **at most 6** of 47 real stars with nothing planted (old: 8), and own shape fires on no more stars than catalogue shape.
5. **Still no 90%** for any moon these planets can hold at 0.25 Hill radius, and 0.10 Hill stays the hardest distance.
6. **Own shape matters little** for sensitivity: `red_own` and `red_cat` 50% sizes within 0.1 Earth radii of each other.

## What a result here cannot say
Nothing about whether any star has a moon. It measures how small a planted moon this fit would catch on these stars, with guessed planet masses.
