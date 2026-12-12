# Exomoon research

**Short answer: with Kepler data alone, the smallest moon we can reliably see is about 1.4 to 1.5 Earth radii, which is roughly 3% or more of its planet's mass. A one-Earth-radius moon is caught only about 10% of the time. The method's false alarms are about 1%. A first real search of 74 Kepler stars found nothing above the cutoff.** That is a "nothing found" result, not proof that those stars have no moons.

This folder holds everything from the exomoon work: code, plans, results, data tables and write-ups. Each subfolder has its own README that says what every file is.

## Wording used throughout
- Nothing here is a discovery, a confirmation or a validation. A moon signal that rests on Kepler data alone is capped at **Weak candidate** (the project's tier ladder: Strong candidate, Vetted, Weak candidate, Unconfirmed signal, Ruled out).
- "Not measured" is never counted as a pass.
- Plans and predictions were written down and fingerprinted (SHA-256) *before* each run. The plan files here are verbatim copies, so they match the hashes in the `hashes/` folders. Please don't edit them.
- Write-ups are verbatim records from when they were written. They mention GitHub pauses, project threads and paths on the machines that ran them. The code keeps the paths it was run with (for example `/tmp/nm/lc`, `/home/user/transit-trials/searches`); override them with the environment variables the scripts read (`NM_LC`, `NM_NBR`, `TT_SEARCHES`).

## The story, in order

| Step | Question | Answer | Where |
|---|---|---|---|
| 1. Fake-moon generator | Can we make light curves with a known moon in them, so we can measure what a search would catch? | Yes. On simulated clean data, quiet stars show Earth-radius moons; noisy stars need 2 to 3 Earth radii. A neighbouring planet or a starspot can fake a moon's timing signal. | [01-fake-moons](01-fake-moons/) |
| 2. Kepler sensitivity | Does that hold on real Kepler stars? | No, it is worse. On 47 real stars the cheap screens catch about 1 in 15 one-Earth-radius moons and half of moons at about 1.7 Earth radii. A fitted planet-plus-moon model barely improves on that (1.66). | [02-kepler-sensitivity](02-kepler-sensitivity/) |
| 3. Noise model | Is Kepler's slow star noise the bottleneck? | It was a bottleneck for false alarms (now 1.0%), not for sensitivity (1.47 vs 1.58 Earth radii: no clear gain). | [03-noise-model](03-noise-model/) parts 3-4 |
| 4. Real-star null | Why do real stars score higher than upside-down copies? | The planets' own transit-to-transit changes. With a null that includes them, the fit fires on 1 of 46 stars with nothing planted (18 before), false alarms 1.2%, 50% catch at about 1.4 to 1.5 Earth radii. | [03-noise-model](03-noise-model/) part 5 |
| 5. Real search | Does any fresh Kepler star show a moon-sized signal? | None of 74 measurable stars fired (3 not measurable). A planted-moon check on the same 74 stars catches 2% at 1 Earth radius and 14% at 1.5. A second group (64 stars, period 60 days or more) is **still running**. | [04-real-search](04-real-search/) |
| Side check | Can public JWST data show the claimed moons of STORM 58? | Not with crude photometry; the method was too crude to say either way. | [05-storm58-jwst](05-storm58-jwst/) |

## Key numbers
| Number | Value | Source |
|---|---|---|
| Smallest moon caught half the time (best case, simulated) | about 0.8 to 1.4 Earth radii depending on star noise | [01-fake-moons/MOON_SENSITIVITY.md](01-fake-moons/MOON_SENSITIVITY.md) |
| Same, real Kepler stars, cheap screens | 1.7 Earth radii | [TTS-0306](02-kepler-sensitivity/TTS-0306/README.md) |
| Same, fitted moon model | 1.66 Earth radii | [TTS-0307](02-kepler-sensitivity/TTS-0307/README.md) |
| Same, with slow-noise model | 1.47 Earth radii (old fit, same cutoff: 1.58) | [PART3](03-noise-model/reports/PART3.md) |
| Same, with a null built from the star's own transits (final method) | **1.39 Earth radii** (28 stars) to **1.46** (45 stars) | [PART5](03-noise-model/reports/PART5.md) |
| One-Earth-radius moon caught | 10 to 11% (final method) | PART5 |
| False alarms on upside-down nulls | 1.19% (95% range 0.93 to 1.53%) | PART5 |
| Real stars firing with nothing planted | 1 of 46 (K00108.02, not a moon lead) | PART5, [STEP1](04-real-search/reports/STEP1_K00108.02.md) |
| Real search, fresh stars | 0 fired of 74 measured, 3 not measured | [REPORT](04-real-search/reports/REPORT.md) |
| Catch rate on those 74 stars | 2.0% at 1 Earth radius, 14% at 1.5, 27% at 1.75, 37% at 2.0; 50% not reached up to 2.5 | [data7/SUMMARY.txt](04-real-search/data7/SUMMARY.txt) |

Moons above about 3% of the planet's mass are caught about 30% of the time at best. Nothing reaches a 90% catch for any moon these planets can physically hold.

## Folders
- [STRATEGY.md](STRATEGY.md): the search strategy and plan (written 5 Dec 2026, with a status section updated 11 Dec): how a moon shows up, why earlier claims struggled, the rules.
- [01-fake-moons](01-fake-moons/): the fake-moon generator, the three cheap screens, and the first simulated sensitivity tables (from the DIPLO toolkit).
- [02-kepler-sensitivity](02-kepler-sensitivity/): the first two runs on real Kepler light curves (TTS-0306 and TTS-0307, from the transit-trials repository).
- [03-noise-model](03-noise-model/): parts 3, 4 and 5: the slow-noise model, masking neighbour planets, and the real-star null.
- [04-real-search](04-real-search/): the first real moon search, a close look at K00108.02, the planted-moon check and a second group in progress.
- [05-storm58-jwst](05-storm58-jwst/): the attempt to see the STORM 58 moon dips in JWST data.

## Status and what's missing
- **In progress:** the 64-star group at period 60 days or more ([plan](04-real-search/plans/PLAN6.md)) was still running when this folder was assembled. No results for it are included yet; only its plan, hashes, input lists and light-curve manifest.
- The planted-moon check (part 7) is summarised in `04-real-search/data7/SUMMARY.txt`. Its write-up in `REPORT.md` has not been written yet, so the README in that folder gives a reading of the numbers and says so.
- Kepler-1625b and Kepler-1708b (the two published moon claims) are used as held-out checks once each and must not be used to tune anything ([TTS-0307](02-kepler-sensitivity/TTS-0307/README.md)).
- Light curves (about 115 MB in total) are not committed. Each folder has a manifest with SHA-256 hashes and a fetch script.

## Where the work came from
- DIPLO toolkit (GitLab mirror of derek/diplo, PR 98): `01-fake-moons`.
- derek/transit-trials: `searches/TTS-0306`, `searches/TTS-0307` (copied unchanged), at commit `f90fc22`.
- Project thread files (`exomoons/` in the project folder): `03-noise-model`, `04-real-search`, `05-storm58-jwst`.
