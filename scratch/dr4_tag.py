"""Tag DR4 arXiv papers by data product (keyword match on title+abstract).
Writes scratch/dr4_tagged.txt (one line per paper) and scratch/dr4_product_counts.txt.
Keyword tagging is a first pass only; final matrix in docs/kb/03 is hand-checked.
"""
import json, os, re, collections
D = os.path.dirname(os.path.abspath(__file__))
papers = json.load(open(os.path.join(D, "dr4_arxiv.json"), encoding="utf-8"))

PRODUCTS = {
    "epoch_astrometry": r"epoch astrometry|astrometric time series|epoch-astrometry|individual.*astrometric",
    "nss_orbits": r"non-single|nss|astrometric orbit|astrometric binar|two.body|orbital solution|acceleration solution",
    "epoch_photometry": r"epoch photometry|light curve|photometric time series",
    "vari_tables": r"variab|vari_|periodic|pulsat|cepheid|rr lyrae|eclipsing|long.period",
    "epoch_rvs_spectra": r"epoch rvs|rvs spectra|epoch spectra|epoch radial velocit|radial velocity time series",
    "epoch_xp": r"epoch xp|xp epoch|bp/rp spectra|xp spectra|bp and rp spectra",
    "ap_tables": r"astrophysical parameter|apsis|gsp-phot|gsp-spec|esp-|flame|h.alpha|ultracool",
    "vari_unsupervised": r"latent|unsupervised|variational autoencoder|neural network",
    "oa_outliers": r"outlier|self-organi[sz]ing|\bsom\b|outlier analysis",
    "source_env_residual": r"source environment|seapipe|residual image|diffuse light",
    "crowded_field": r"crowded",
    "spurious_signal": r"spurious|scanning.law|scan.angle",
    "science_alerts": r"science alert|gaia alert|\balerts?\b",
    "optical_pair": r"optical pair",
    "bam": r"\bbam\b|basic angle",
    "sso": r"asteroid|solar system object|small bod|minor planet|\bsso\b",
    "quasar_crf": r"quasar|crf|celestial reference|agn",
    "microlensing": r"microlens",
    "exoplanet": r"planet",
    "black_hole_ns": r"black hole|neutron star|compact object|dark compan",
    "clusters_streams": r"cluster|stream|moving group|association",
    "galactic_dyn": r"galactic disc|galactic disk|bar |spiral|kinemat|rotation curve",
}
counts = collections.Counter()
lines = []
for p in papers:
    if p["published"] < "2026-06":
        continue
    txt = (p["title"] + " " + p["abstract"]).lower()
    dr4 = bool(re.search(r"dr4|data release 4", txt))
    dpac = "Gaia Collaboration" in " ".join(p["authors"]) or "Gaia Data Release 4" in p["title"] or p["title"].startswith("Gaia DR4:")
    tags = [k for k, rx in PRODUCTS.items() if re.search(rx, txt)]
    for t in tags:
        counts[t] += 1
    lines.append(f'{p["id"]} | {p["published"]} | {"DPAC" if dpac else "ext"} | dr4={int(dr4)} | {p["n_authors"]}au {p["authors"][0] if p["authors"] else ""} | {p["title"][:110]} | {",".join(tags)}')
open(os.path.join(D, "dr4_tagged.txt"), "w", encoding="utf-8").write("\n".join(lines))
open(os.path.join(D, "dr4_product_counts.txt"), "w", encoding="utf-8").write(
    "\n".join(f"{k}: {v}" for k, v in counts.most_common()))
print(len(lines), "DONE")
