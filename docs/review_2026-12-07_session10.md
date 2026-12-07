# Review after session 10: what is working, what is not, what we change (2026-12-07)

Written against the 11 principles in `Gaia Discovery Project.txt` and the user's rules (simplicity,
copy what works, under-studied data, validate everything). Evidence is from `docs/trial_log.md` #41-#48.

## What the evidence says

| Channel | Trials | Searched | Survived our own checks | Verdict |
|---|---|---|---|---|
| Long dimming (alerts + DR4 red dwarfs) | #26-#43 | ~5,000 alert light curves, 372 DR4 light curves | tiers A 16, B 27, C 125 (after the ATLAS batch) | Works. Multi-survey confirmation is the reason. About half of tier A has a DR4 class (YSO/LPV/CV/ECL) that may explain the fade. |
| RV anomalies, amplitude ranking | #44, #44a-d | 72,273 stars (G_RVS <= 12); top 30 by amplitude | 0 of 30 (all single bad transits) | Ranking by an extreme value selected pipeline failures. |
| RV anomalies, scatter ranking | #44e | top 40 by robust scatter | 18 orbit-like; 4 have DR3 SB1 orbits (3 periods match to < 0.1%), 3 flagged for a bright neighbour, 12 new | Works once the ranking is robust. |
| VIMs | #45 | 3,775 | stopped: validity test failed | Low discovery potential; test could not work. |
| Short-timescale raw table | #46, #46a | ~470k hits | stopped: artefact population | Led to the DR4 BLAP class (#46b, #48). |

## What we are doing right
1. **Pre-registration plus controls stopped four false populations before any claim**: RV faint-star
   artefacts (#44c), RV single-transit outliers (#44d), the short-timescale pile-up (#46a), VIM directions
   (#45). Principle 5 is working: nothing went into the candidate list without passing a test that a
   known object also passes.
2. **Root causes, not workarounds, for data access.** ESA TAP and DataLink have been down for a day; the
   bulk CDN now serves both epoch photometry (#42) and epoch RVs (#44d). Nothing depends on DataLink.
3. **Simple methods.** Every working filter is a rule, a robust statistic, a Lomb-Scargle periodogram or a
   chi-square test. The one ML model (unsupervised random forest, #41) agreed with the rules (12 of 13
   top dippers already found), so it did not earn a place as a selection step. That is the user's point
   about complexity, measured on our own data.
4. **Known objects as free controls.** The scatter-ranked RV list contained SIMBAD spectroscopic binaries
   we did not plant; the verifier recovered 4 of 5 of them as orbits. That is an independent check.

## What we are doing wrong
1. **Ranking by the extreme of a summary statistic.** Three times (largest RV amplitude, largest VIM
   offset, highest short-timescale frequency/amplitude) the top of the list was pipeline failure. Rule from
   now on: rank by a robust statistic (scatter, IQR, a count of consistent epochs), never by a maximum.
   This is the "anomalies in the data vs anomalies in the universe" trap of Principle 8.
2. **Reading the DPAC caveats after setting cuts** (#44c). Rule: before any new channel, read the
   processing paper's validation and known-issues sections and write the artefact model into the
   pre-registration.
3. **Controls that could not be measured** (#46b): the BLAP ZTF check used bulge BLAPs that ZTF barely
   covers (2 of 18 usable). Rule: check that the control set has data in the confirming survey before
   relying on it; otherwise use injection-recovery on real light curves (#46c).
4. **Overloading one mirror, and misreading why it was slow.** ARI is our only working Gaia TAP. We
   blamed load, but vari_* range queries take ~600-900 s however small the range, i.e. a full scan per
   query; chunking made it 48 times worse. Fix: whole-table products are read column-wise from the bulk
   parquet files (`gaia_bulk.scan`; 8 classifier files in 8 s). ARI is used only for primary-key lookups.
5. **Too few non-dimming candidates for the time spent.** Day 2 ended with 0 verified non-dimming
   candidates; most effort went into finding out which DR4 products are artefact-dominated. That knowledge
   is now written down (kb/10, kb/11), so it should not be paid for twice.

## Added after session 12
6. **Silent failures.** VizieR returned errors for every query (CDS is down), and two scripts counted
   that as "no catalogue match". Rule: a check that errors must report ERROR and be counted as not done,
   never as a negative.
7. **Calibrate significance on real data before using it.** The ZTF Lomb-Scargle FAP said < 1e-4 for 37%
   of non-BLAP light curves. Injection-recovery on real light curves (#46c) is now required before any
   period-based confirmation.
8. **Physics checks catch what statistics miss.** The "brown dwarf" reading of the 1-day RV candidates
   failed a simple synchronisation argument (#44f). Each candidate class gets one physical consistency test.

## What changes
- Robust ranking + independent confirmation is the template for every new channel.
- The DR4 classifier's rare classes (#48) are the cheapest route to new anomaly candidates: DPAC has
  done the light-curve classification; the unexplored part is which of them are new, and whether an
  independent survey confirms them.
- Candidate counts are reported per channel with the check each candidate passed, so a "candidate" always
  means the same thing.
