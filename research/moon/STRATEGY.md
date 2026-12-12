# Exomoon search strategy

*Design written 5 Dec 2026; updated 11 Dec 2026 with what was built and measured (next section). Plain words first. The original design text below the status section is kept as written; where it differs from the status section, the status section is current. Also kept as a Claude doc: <https://claude.ai/artifact/KYWqhYxbTfNMqpiNhLJzPo>.*

## The short version

Nobody has ever confirmed a moon around another star. Two candidates exist, and both are disputed. So the honest goal is not "find a moon". It is: **build a search that cannot be fooled the way earlier ones were, prove it on fake moons we plant ourselves, and then run it on Kepler with every rule written down before we look.** The most likely result is a table of limits ("no moon bigger than X around these planets"). A moon-like lead is possible but a long shot, and it could never rise above a weak tier from archival data alone.

The thing that went wrong in earlier claims is that the answer changed depending on how the light curve was cleaned. Our strategy is built around that: we run every candidate through several cleanings and the **worst** one sets the tier.

## What has been done since (5 to 11 Dec)

The fake-moon test set and a noise-aware fit are built and measured on 47 real Kepler stars. The smallest moon the fit catches half the time is about 1.4 to 1.5 Earth radii, and below about 1 Earth radius it is blind. The planned order of work further down is now out of date; the table is the current state.

| Date (PT) | Step | Result |
| --- | --- | --- |
| 11 Dec | Part 5: null built from each star's own real transits (Modal, 47 stars) | Fit fires on 1 of 46 real stars with nothing planted (18 before). 50% catch at 1.39 to 1.46 Earth radii; a 1 Earth-radius moon is caught 10 to 11% of the time. The extra signal came from the planets' own transit-to-transit changes. |
| 10 Dec | Part 4: other known planets' transits masked | False alarms on upside-down copies 1.1%, but real stars fired on 18 of 46, so cutoffs from the copies were too lax. |
| 10 Dec | Part 3: slow-noise model in the fit | 50% catch at 1.47 Earth radii (old fit 1.58); noise is no longer the bottleneck. |
| 9 Dec | Part 2: planet-plus-moon fit against the simple screens | 50% at 1.66 against 1.75 Earth radii; works with only 2 transits; false alarms 2.2% against 5.1%. |
| 9 to 10 Dec | Part 1: fake moons planted in 47 real Kepler stars | 1 Earth radius caught about 7%, 1.5 about 32%, 2 about 72%; most hosts can only hold moons under 1.7 Earth radii. |
| 5 Dec | Fake-moon generator built (diplo PR 98) | First sensitivity numbers on simulated light curves only. |

A real search on fresh stars has also run: nothing found on 74 of 77 stars (3 not measurable), and K00108.02, the one star that still fires in part 5, is not a lead. A planted-moon check and a 64-star run were in progress when this was written. Kepler-1625b and 1708b are untouched, as the plan says. Write-ups: [03-noise-model](03-noise-model/) (parts 3 to 5) and [04-real-search](04-real-search/); the overview is in [README.md](README.md).

One caution from part 5: a real moon changes its planet's timing and depth, and the new null copies those changes, so a real moon on a star with large variation could hide in it.

## How a moon shows up

Three signals, from background knowledge (the original papers were not re-read for this section, so check before quoting):

- **Early or late dips (timing).** Planet and moon circle a shared centre, so the planet's dips drift a little early and late. A moon one Earth-mass around a Jupiter-like planet in a 1-year orbit gives roughly a minute (rough calculation); a Neptune-mass moon, tens of minutes. This is why DIPLO 0.14 (timing of each dip) comes first.
- **Dip length changes.** The planet's speed across the star changes slightly as it wobbles, so the dips get a little longer or shorter. A real moon ties this to the timing signal in a specific way, which makes it a useful cross-check.
- **The moon's own dip.** A small extra dip beside the planet's, in a different place each time. Stacked over many transits it also leaves a faint shoulder around the planet's dip (the "orbital sampling effect", [Heller 2014](https://arxiv.org/pdf/1403.5839)).

## What has been tried, and why claims struggled

| Case | What was claimed | What happened |
| --- | --- | --- |
| [Kepler-90g](https://www.osti.gov/scitech/biblio/22364420) | A possible moon, from the HEK project | Judged a false positive. |
| [Kepler-1625b-i](https://ar5iv.labs.arxiv.org/html/1806.04672) | Neptune-sized moon, Kepler plus Hubble (2018) | A [Hubble re-analysis found no evidence](https://arxiv.org/pdf/1904.10618); the dispute continues. |
| [Kepler-1708b-i](https://arxiv.org/abs/2201.04643v1) | A moon about 2.6 Earth radii across, 4.8 sigma, 1% false-alarm rate from injection tests; the one survivor of 70 cool giants | [Heller and Hippke 2024](https://arxiv.org/abs/2312.03786) said the evidence depends on the cleaning step and called both candidates refuted. |
| Both, 2025 | | [Kipping and colleagues replied](https://www.nature.com/articles/s41550-025-02547-1) that the refuters' fits missed a better solution and their data was noisier. Both candidates "remain viable but need further observations" ([the preprint](https://arxiv.org/abs/2401.10333v1)). No resolution seen. |
| [Kepler-167e (JWST, Nov 2025)](https://pith.science/paper/2511.15317) | One transit, twelve analysis variants | 7 of 12 favoured a small moon, but the signal can't be told apart from a starspot; authors lean to "no detectable moon" and want another transit in Oct 2027. |
| [HD 95338b (CHEOPS, 2025)](https://arxiv.org/pdf/2507.15318v1) | Moon search with a new sequential method | No moon; upper limit about 0.6 Earth radii at 1 sigma; planted moons down to 0.8 Earth radii recovered at over 3 sigma. |
| [HEK survey of 41 Kepler candidates](https://arxiv.org/pdf/1503.05555) | Full photodynamical fits | No compelling moon. Sensitive to Earth-mass moons in about 40% of cases. A simple radius-only search would have flagged about a quarter of all stars falsely. About 33,000 CPU hours per star. |
| [2026 survey of 24 candidates](https://arxiv.org/html/2609.07320) | Which proposed moons could even survive | Many are dynamically unstable or below Kepler's reach; Solar-System-like moons stay below current thresholds. |

Caveat: abstracts and summaries of these papers were read, not the full texts. Numbers above are from those summaries.

**Four lessons we build in:**

1. The verdict moves with the cleaning choice, in both directions. So we never pick one cleaning.
2. Fits of a planet plus a moon have several possible answers; a fitter can miss the best one. We start fits from many places and report all that were tried.
3. Slow, uneven noise (starspots, instrument drift) makes fake moons. HEK saw this in a quarter of stars.
4. A claim that needs one special analysis to appear is a lead, not a result.

## Our strategy

### 1. Preregister first

Before any real moon fit is run: the target list, the tests, the cutoffs and the tier rules are frozen in a new calibration file (the same rule as every DIPLO science change). The fake-moon answer key is made and sealed by a different step than the one that grades it, as in the project's blind-test protocol (`docs/BLIND_TESTS.md` in derek/transit-trials).

### 2. Pick targets where a moon is possible and findable

Keep a Kepler planet if it has:

- a **long orbit** (roughly 50 days or more): close-in planets lose moons to tides, and the zone where a moon can stay put is bigger for wide orbits;
- a **big planet** (Neptune-size or larger): a big planet can hold a big moon, and deep transits give precise timing;
- **at least about 4 clean transits**: fewer is *not measured*, never a pass;
- a **quiet star** (low spot activity);
- **no neighbour planet explaining timing** (others in the system are checked, and a timing signal that a known neighbour predicts is set aside).

How many Kepler planets pass was not counted at the time of writing; the guess was tens to low hundreds, and the first job was to count them from the NASA archive list.

### 3. Cleaning that cannot invent a moon

- Cut a window around each transit (a few transit-lengths either side) and fit the baseline **together with** the planet and moon model, not before it. Cleaning first and fitting second is where a cleaning step can bury or create a moon.
- Repeat with at least four different baselines (a stiff polynomial, a flexible one, a biweight filter, a Gaussian-process fit). This is the "twelve analysis choices" idea from the JWST paper.
- **The tier uses the worst variant.** If the moon appears in some variants and not others, it is an Unconfirmed signal at best.

### 4. Combine the signals, cheaply first

Cheapest tests first (the DIPLO rule), expensive fit last:

1. Time of each dip (0.14): is there more scatter than noise predicts? Is it periodic?
2. Duration of each dip: does it move in the way a moon predicts relative to timing?
3. Residuals after removing the planet: a stacked, planet-frame look for the shoulder and for single extra dips.
4. Survivors only: the full planet-plus-moon fit with many starting points. This is the expensive part (see architecture notes).

Gates written for moons (each must fail on purpose once, per repo rules):

- timing signal not explained by a neighbouring planet;
- timing and duration signals agree with one moon;
- moon dip does not vanish in any cleaning variant;
- same signal in both Kepler flux products and in odd and even seasons;
- moon orbit is stable and outside the planet's Roche limit;
- not a starspot crossing (spot crossings repeat with the star's spin, moons with the moon's orbit);
- null controls pass (next section).

### 5. The fake-moon test set (must exist first)

Plant moons into real Kepler light curves and grade recovery:

- moon radius, moon mass, distance from the planet, tilt and phase all varied;
- planted into stars that have **no** planet at those times, and into the actual targets;
- **negative controls:** planets with no moon, planets with a neighbour causing timing shifts, planted starspot crossings, and planted slow noise;
- the output is a recovery map: "moons of this size at this distance are found this often, with a 95% range".

### 6. Null tests

- **Upside-down** light curves (dips become bumps), the same trick used for planets. (Part 5 showed these alone are too lax for real stars; see the status section.)
- **Shuffled** transit order, which should kill a real moon's timing pattern but not instrument trends.
- **Pretend planets:** run the whole moon search on stars with no planet, at made-up transit times.
- **Other planets:** same cleaning and gates applied to non-target Kepler planets.
- Cutoffs come from these null runs, never from a star we like.

### 7. The two famous candidates are a test, not a target

Kepler-1625b and Kepler-1708b are good known-answer tests of our method. We run them last, report them next to a method result that was frozen beforehand, and **never tune anything to them** (the repo's "motivated_by" trap).

## How small a moon could we find? (back-of-envelope, to be replaced by the fake-moon results)

A moon's dip depth is its radius over the star's radius, squared. For a Sun-like star:

- Earth-size moon: about 84 parts per million. A Kepler transit of 10 hours on a typical star is noisy at roughly 50 ppm over that time, so one transit gives a signal of about 2 times the noise. Stacking 4 transits helps only if you know where the moon dip falls, which you don't. **Marginal.**
- Neptune-size moon (about 4 Earth radii, the size claimed for Kepler-1625b-i; the Kepler-1708b-i claim is smaller, 2.6 Earth radii, so about 7 times deeper than Earth-size): the 4-radii case is about 16 times deeper than Earth-size. **Detectable on good stars.**

The realistic guess at the time: on the best few dozen stars, moons of about 1.5 to 2.5 Earth radii; on a typical target, about 3 Earth radii or more. Solar-System-like moons (Earth's Moon, Ganymede) are out of reach with Kepler, which the [2026 survey](https://arxiv.org/html/2609.07320) also says. HEK's own result (Earth-mass moons in about 40% of cases) sits in the same range. These were estimates, not measurements; the measured numbers are in the status section above (about 1.4 to 1.5 Earth radii for the best method).

## Where we could add something new, and where we'd only repeat HEK

**Likely repeat:** the underlying fitting idea and most likely result. HEK ran full fits on 57 hand-picked planets and found nothing. Expect a similar null.

**Possibly new:**

1. **Open, graded and frozen.** Published recovery maps for the method itself, and moon-search code anyone can rerun with the never-get-worse scorecard. No public release that does this was found, but the search was not exhaustive.
2. **The worst-cleaning rule.** It directly addresses the Kepler-1625/1708 dispute, and nobody was seen making it the tier rule.
3. **Breadth.** Cheap screens over every qualifying long-period giant, not a hand-picked 41 or 70, with a limit for each planet.
4. **Seasons and spots.** Using Kepler's four years to separate moon dips from starspot crossings, the explanation raised for Kepler-167e.

A find is not promised. The sure deliverable is the method plus limits.

## Project rules for this search

- Words: "moon-like signal", "candidate". Never "discovered", "confirmed" or "validated".
- Tiers: from Kepler data alone, **no higher than Weak candidate**. Confirmation needs new observations (Hubble, JWST), which we cannot take. "When in doubt, downgrade."
- Not measured is never a pass: fewer than 4 clean transits, a failed cleaning variant, or a non-converging fit.
- Preregistered, sealed fake-moon key, release bot and review gate as usual.
- No outreach and no Zenodo without the project lead's go-ahead.

## Order of work (as planned on 5 Dec; superseded by the status section)

1. Count qualifying Kepler planets (small, needs 0.13's Kepler access, or the archive list directly).
2. Build the fake-moon generator and a sensitivity map on simulated light curves. This needs neither Kepler nor 0.14, so it can start now.
3. 0.13 (Kepler) and 0.14 (per-dip timing) land.
4. Freeze targets, gates and cutoffs in a new calibration file; run null controls.
5. 0.15: run on Kepler; publish the limit table and any leads.

## Architecture and speed flags

- **Compute is the bottleneck, not data.** We need a few hundred stars, so data volume is modest, but HEK reported about 33,000 CPU hours per star for full fits. We cannot afford that for the fake-moon set (hundreds of stars times hundreds of plants times four cleanings). Needs a fast approximate moon model for the screen, with the full fit reserved for survivors. A GPU or JAX version is the same idea as the "later" TRICERATOPS item in the roadmap. (Update: the fast linear fit runs about 1.1 s per fit, and the 47-star real-star-null run took 15 minutes on Modal, one container per star.)
- **Runs must be sharded** (cloud thread machines go away when quiet): GitHub Actions at the time of writing, Modal for the part 5 run.
- **Kepler data sources.** Use MAST first, with the AWS copy as fallback (project rule: never just wait on a server), and say which was used.
- **Per-dip timing (0.14) is the shared foundation.** Its errors must include slow noise, or every moon test inherits false precision. Worth extra design time.
- **Scorecard growth.** A moon recovery set should become a scorecard column, so 0.15 is graded by never-get-worse like everything else.

## Questions asked on 5 Dec (answered, kept for the record)

1. Agree the goal is "method plus limits first, a lead only if it earns it"?
2. Agree to cap Kepler-only moon signals at Weak candidate?
3. Start the fake-moon generator now (step 2 above), before Kepler lands?
4. Treat Kepler-1625b and 1708b as held-out tests only?

Answers: yes to the four rules on 5 Dec 2026 (recorded in the DIPLO roadmap, item 0.15).
