# Hunting for hidden stars in Gaia DR4

**A one-week search of the European Space Agency's newest star catalogue for things nobody had found yet: invisible companions
heavier than the Sun, white dwarfs hiding next to ordinary stars, three-star systems, and stars that mysteriously fade.**

The full write-up is a journal-style paper: [`paper/main.pdf`](paper/main.pdf) (21 pages, with figures, tables and references).

---

## The short version

On 2 December 2026 the [Gaia](https://www.cosmos.esa.int/gaia) space telescope team published their fourth data release
(DR4). It measures the positions, motions and brightness of about two billion stars, and for the first time it contains
millions of binary-star orbits together with the star-by-star velocity measurements behind them.

This project asked one question: **in the first week after release, before anyone else gets there, what can a single
person with a laptop find in this data that science doesn't know about yet?**

Over five days (5–9 December 2026) the project:

- scanned **3.66 million** binary-star orbits, **13,000** stellar alerts and the light curves of thousands of stars;
- cross-checked candidates against **about a dozen other telescopes and surveys** (ZTF, ATLAS, NEOWISE, GALEX, LAMOST,
  DESI, ...);
- checked every "discovery" against the literature, star catalogues and **469** research notes other groups posted in the
  same week;
- logged **216 experiments**, including every one that failed;
- and wrote everything up as a [scientific paper](paper/main.pdf).

## What we found

None of these is a confirmed discovery yet. Confirming them needs a large telescope and a spectrograph. But each one has
passed tests that could have failed, and each list says how much to trust it.

| Finding | How many | In plain words |
|---|---|---|
| **Neutron-star or massive white-dwarf candidates** | 8 | Ordinary stars being pulled around by an invisible companion weighing 1.3–1.6 times the Sun. Nothing that heavy and that dark is a normal star, so the companion is most likely a neutron star (the collapsed core of an exploded star) or an unusually heavy white dwarf. Gaia's own velocity measurements confirm all eight orbits. |
| **Hidden white-dwarf companions** | 4,325 (+3,258 lower quality) | Stars whose wobble shows a companion too heavy to be invisible unless it is a white dwarf, a burnt-out star. About 84% of the main list are expected to be real. Four independent checks agree, including ultraviolet light from the hot white dwarfs. |
| **Three-star systems** | 1,739 | Systems where an eclipsing pair of stars is orbited by a third star. Their orbits are lined up like a flat disc far more often than chance allows (p = 10⁻²⁹), which shows that the systems are real. |
| **First orbits of hot subdwarf stars** | 320 | Known stars whose binary orbits had never been measured. They are unusually round, the fingerprint of the two stars having once swapped mass. |
| **Mysteriously fading stars** | 22 + 2 leads | Stars that dimmed by up to 2 magnitudes for months to years. The two best leads, Gaia19dpn and Gaia17akq, need follow-up spectroscopy. |
| **Problems in the DR4 data itself** | 10+ | Pitfalls that will trip up other researchers, such as a changed time convention in the orbit table, unreliable eccentricities for very tight binaries, and a batch of spurious "black holes" near the ecliptic poles. |

All candidates are in machine-readable tables under [`paper/tables/`](paper/tables/), each with a confidence level from
L0 (a candidate only) to L3 (confirmed by an independent measurement).

### A new technique

The main methodological result is a **phase-locked velocity test**. Gaia measures a binary star's orbit in two independent
ways: by watching the star wobble on the sky, and by measuring its velocity towards and away from us. If the companion is
dark, the wobble predicts the exact shape, timing and size of the velocity curve in advance. So instead of fitting a
curve to noisy data, which can find patterns in noise, the test checks whether the data follow a curve that was fixed
before looking. Noise can't do that by chance.

What it looks like (the red line is the prediction, made with no free amplitude; the dots are Gaia's measurements):
[`paper/figures/fig_l3_rv.pdf`](paper/figures/fig_l3_rv.pdf). The other figures are in
[`paper/figures/`](paper/figures/).

## How it works

```mermaid
flowchart LR
    A[Gaia DR4 archive<br/>~2 billion stars] -->|targeted queries,<br/>no bulk download| B[Local cache<br/>~2.7 GB]
    B --> C[Search channels<br/>orbits, alerts, light curves]
    C --> D[Physics tests<br/>mass function, AMRF,<br/>phase-locked RVs]
    D --> E[Independent checks<br/>ZTF, ATLAS, NEOWISE,<br/>GALEX, LAMOST, DESI]
    E --> F[Novelty checks<br/>SIMBAD, ADS, arXiv,<br/>Zenodo, catalogues]
    F --> G[Candidate tables<br/>+ claim level]
    G --> H[Paper<br/>figures & tables]
```

1. **Get the data without downloading it.** The full DR4 data are terabytes; the epoch photometry alone is 5.3 TB. The
   project instead sends queries to the archive servers, reads only the pieces of the bulk files it needs, and caches
   every answer together with the query that produced it. The whole project fits in about 2.7 GB.
2. **Search.** Each search channel looks for one kind of object, using the selection rule that published research has
   already shown to work. Examples are the astrometric mass function that found Gaia's black holes, and the AMRF
   triage of Shahaf et al. for white-dwarf companions.
3. **Test the population, not just the stars.** A list of candidates only counts if the whole list behaves like the
   class of object it claims to be. One example: white-dwarf companions must have round orbits. This rule caught a list
   of 184 "white dwarfs" that had passed every single-star test.
4. **Confirm with other telescopes.** Every fade or orbit is checked in independent data. The same check is also run on
   a stretch of time when nothing happened, which measures how often the check is fooled.
5. **Check it's actually new.** SIMBAD, NASA ADS full text, arXiv papers, DPAC's own tables, published catalogues and
   Zenodo research notes. Each check first has to find a known object, so that a broken service can't pass as "nothing
   found".
6. **Write it down.** Every experiment, with its pass/fail rule written *before* running it, goes into
   [`docs/trial_log.md`](docs/trial_log.md). Failures stay in.

## How much data

| | |
|---|---|
| Stars in Gaia DR4 | ~2 billion (2.8 billion sources) |
| Binary-star solutions read locally | 5.9 million (3.66 million astrometric orbits) |
| Stellar mass estimates read locally | 4.3 million |
| Orbits put through the white-dwarf triage | 1.3 million |
| Sources with two different orbit solutions (triple search) | 223,438 |
| Binaries with rotation periods (spin-orbit test) | 455,239 |
| Gaia alerts scanned / fading events vetted | ~13,000 / 936 |
| Research papers and notes checked for prior claims | 300+ arXiv papers, 469 Zenodo records |
| Experiments logged | 216 |
| Local storage used | ~2.7 GB |

## Problems we ran into

Most of the hard parts were not astronomy.

- **Half the internet was down.** The main astronomy databases in Strasbourg (SIMBAD, VizieR) had been offline since
  October after a cyber-security incident, and Gaia's own data services kept returning errors. The fix was to find
  mirror servers in South Africa, the US and China, and to build a "service matrix" of 39 endpoints, each with a
  known-answer test.
- **Our own bugs were the biggest source of false results.** A 400-day error in a date conversion made our best
  candidate look disproven. A time convention carried over from the previous data release scrambled every orbit's
  timing. Star IDs too long for floating-point numbers were silently rounded. Each bug was caught by a test that should
  have passed and didn't, and each fix was written up with its root cause ([`docs/root_causes.md`](docs/root_causes.md)).
- **We weren't the only ones looking.** In the week after release, other groups posted 469 Zenodo records on DR4. Some
  of our "new" finds, including our first best candidate, had already been posted. Every overlap was removed and
  reported in the paper.
- **The data have their own traps.** Spurious orbits, artefacts in velocity measurements of faint stars, and catalogue
  columns renamed between releases. These are now documented for others.
- **A laptop shell that froze.** Long-running jobs blocked the terminal, so everything long runs as a detached
  background job with logs and a watchdog ([`tools/`](tools/)).

## What worked and what didn't

**Worked:** copying published, proven selection methods; combining two independent Gaia measurements of the same star;
testing whole populations against known physics; known-answer tests on every external service.

**Didn't work, and says so in the paper:** our own home-made selection rules; machine-learning anomaly scores (they
found only things already known); single-measurement anomaly searches; and about 20 other channels that gave nothing
new. They are all listed so nobody repeats them.

## Repository layout

```
paper/          the scientific paper (main.tex/.pdf), figure and table scripts, machine-readable tables
src/            ~100 pipeline modules: archive access, search channels, physics tests, verification, novelty checks
tests/          unit and live-service tests (pytest)
tools/          job launcher, watchdog and status tools for long runs
docs/           trial log, verification plan, root causes, lessons learned, knowledge base (docs/kb/)
results/        candidate lists and verification outputs (CSV)
scratch/        one-off analysis and audit scripts
data/           local cache of archive queries (parquet + the ADQL text that produced each file; not committed in full)
```

Key places to start reading: [`docs/trial_log.md`](docs/trial_log.md) (every experiment),
[`docs/verification_plan.md`](docs/verification_plan.md) (how claims were graded),
[`docs/lessons_learned.md`](docs/lessons_learned.md) and [`src/phase_rvtest.py`](src/phase_rvtest.py) (the
phase-locked velocity test).

## Running it

Python 3.12 on Windows (PowerShell). Main packages: numpy, pandas, scipy, scikit-learn, pyarrow, astropy, astroquery,
matplotlib, requests.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install numpy pandas scipy scikit-learn pyarrow astropy astroquery matplotlib requests pytest
.venv\Scripts\python.exe -m pytest tests -q
```

Some services need free API tokens in a git-ignored `.env` file: `ADS_TOKEN=...` (NASA ADS) and `ATLAS_TOKEN=...`
(ATLAS forced photometry). Never commit them.

Long jobs run detached, with progress in `logs/`:

```powershell
.venv\Scripts\python.exe tools\bg.py src\alert_census.py      # start a job in the background
.\st                                                          # status of every job (running / stalled / crashed / done)
```

Rebuild the paper's figures and tables from the result files, then the PDF (needs LaTeX, e.g. Tectonic or Overleaf):

```powershell
.venv\Scripts\python.exe paper\make_figures.py
.venv\Scripts\python.exe paper\make_tables.py
tectonic paper\main.tex
```

## Status and caveats

Every result here is a **candidate**. The paper grades each list by how much evidence supports it, states the expected
fraction of false positives, and lists the known gaps in the novelty checks. Confirmation needs spectroscopic
follow-up, which this project did not have.

## About

Built by Wilhelm Muller as an independent research project, with the help of an AI coding assistant for code and
drafting. All results were checked against the data products and the trial log.

Gaia data: European Space Agency mission *Gaia*, processed by the Gaia Data Processing and Analysis Consortium (DPAC).
This project also used SIMBAD and VizieR (CDS, via the IDIA and CfA mirrors), NASA ADS, the ARI Heidelberg and GAVO
data centres, NOIRLab Astro Data Lab, NASA/IPAC IRSA, and data from GALEX, LAMOST, DESI, ZTF, ATLAS, ASAS-SN, SkyMapper,
NEOWISE and TESS.
