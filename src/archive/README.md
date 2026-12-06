# Archived modules (2026-12-06, after the internal audit)

These are not imported by anything in `src/`. They are kept so past results stay reproducible.

| File | What it produced | Why archived |
|---|---|---|
| `fetch_latent.py`, `assemble.py` | Track A latent-space sample (73,046 rows, 39 pixels) | One-off fetch, done |
| `score.py`, `score2.py` | Track A kNN/IsoForest and stratified scores (trial_log #3, #4, #6) | Superseded by `score_mm.py`; track A frozen |
| `eb_rv.py` | Track C RV-deficit EBs (trial_log #13, #17): 2 flags, both known contact binaries | Track C killed |
| `competition.py` | arXiv attention map (`results/competition.csv`) | One-off; replaced by `docs/kb/03-dr4-landscape.md` |
| `vet_one.py`, `dip_search.py`, `ztf.py` | Early single-lead vetting and the slow ZTF light-curve client | Superseded by `vet_chain.py` and `deep_vet.py` |

To rerun one: `cd src; ..\.venv\Scripts\python.exe archive\<file>.py` (they import from `src/`).
