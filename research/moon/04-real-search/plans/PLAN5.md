# Part 7: how small a moon could this search have seen? (plan and predictions, written before the run)

Written 12 Dec 2026, about 5:20 AM UTC (9:20 PM Pacific, 11 Dec), by Claude (`claude-sonnet-5-5`). Derek said "Yes" to this step. Same frozen fit and cutoff as [PLAN4.md](PLAN4.md): a star counts as caught when its score exceeds **2.45 x its own median real-star-null score** (from run1, `data6/per_star.csv`). New: moons are planted into each of the 74 measured stars' real light curves (`s04_masked.py` arm B, with `mask_cat`, same neighbour masking), at 0.25 of the Hill radius, radii 0.75, 1, 1.25, 1.5, 1.75, 2, 2.5 Earth radii, 8 random draws each (new seed 309; moons the planet is too light to hold are skipped as before), one container per star on Modal.
Reported: catch rate by radius with Wilson 95% ranges, the 50% size, split by noise (at most 150 ppm by my measure vs above) and by whether the star can hold such a moon. Stars whose own real score already exceeds the cutoff are not an issue (none fired). Then, as a separate group, the 64 further stars at period 60 d or more (same size rule) go through the same real search; kept apart from the 77.

## PREDICTIONS
1. Overall 50% size on the 74 stars: **1.6-2.3 Earth radii** (worse than the quiet old stars' 1.4-1.5, since these are fainter).
2. Catch rate for a 1 Earth-radius moon: **under 10%**.
3. Quiet stars (noise at most 150 ppm) reach 50% at least 0.2 Earth radii smaller than the noisy ones.
4. For 0.75 Earth-radius moons (too small to see): at most 3%.
Counts at 2 Earth radii and up rest on few stars that are heavy enough, and are flagged as unreliable.

## What it cannot say
It is the same single fit, planted moons are idealised (one circular-orbit moon, catalogue-shape planet), and R1 nulls hide moons on high-variation stars; real recovery would be a bit worse.
