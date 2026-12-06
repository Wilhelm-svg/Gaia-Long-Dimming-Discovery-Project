"""Competition map: how many arXiv papers mention Gaia together with each topic / data product?

Uses the arXiv API totalResults count for an abstract search (abs:Gaia AND abs:"<term>").
Counts are a proxy for research attention (Principle 1/2), not a precise bibliometric.
Known artefact: "Be stars" (6478) is invalid because "be" is a stop-word.
Output: results/competition.csv
"""
import time
import urllib.parse
import xml.etree.ElementTree as ET

import pandas as pd
import requests

from tap import RESULTS

TOPICS = {
    # heavily studied (expected)
    "black hole": "black hole", "wide binaries": "wide binar*", "open clusters": "open cluster*",
    "stellar streams": "stellar stream*", "white dwarfs": "white dwarf*", "hypervelocity": "hypervelocity",
    "exoplanet": "exoplanet*", "RR Lyrae": "RR Lyrae", "Cepheids": "Cepheid*", "eclipsing binaries": "eclipsing binar*",
    "long period variables": "long period variable*", "young stellar objects": "young stellar object*",
    "microlensing": "microlensing", "quasars": "quasar*", "brown dwarfs": "brown dwarf*",
    "RUWE": "RUWE", "astrometric acceleration": "astrometric acceleration*",
    # data products / methods
    "XP spectra": "XP spectra", "BP/RP spectra": "BP/RP spectra", "RVS spectra": "RVS spectra",
    "epoch photometry": "epoch photometry", "light curves": "light curve*", "epoch astrometry": "epoch astrometry",
    "anomaly detection": "anomaly detection", "outlier": "outlier*", "unsupervised": "unsupervised",
    "autoencoder": "autoencoder*", "self-organizing map": "self-organi*ing map*",
    "spectroscopic variability": "spectroscopic variability", "spectral variability": "spectral variability",
    "dimming": "dimming", "dipper": "dipper*", "occultation": "occultation*",
    "R Coronae Borealis": "R Coronae Borealis", "symbiotic": "symbiotic", "chemically peculiar": "chemically peculiar",
    "emission line stars": "emission line star*", "Be stars": "Be star*", "flares": "flare*",
    "radial velocity variability": "radial velocity variab*", "scan angle": "scan angle",
    "source environment": "source environment", "crowded field": "crowded field*", "diffuse light": "diffuse light",
    "proper motion anomaly": "proper motion anomal*", "epoch spectra": "epoch spectra",
    "Apsis": "Apsis", "classification outliers": "classification outlier", "residual images": "residual image",
    "Hertzsprung gap": "Hertzsprung gap", "blue stragglers": "blue straggler*", "subdwarfs": "subdwarf*",
    "planetary nebula": "planetary nebula*", "post-AGB": "post-AGB", "Wolf-Rayet": "Wolf-Rayet",
    "ultracool dwarfs": "ultracool dwarf*", "unresolved binaries": "unresolved binar*",
}
API = "https://export.arxiv.org/api/query"
NS = {"os": "http://a9.com/-/spec/opensearch/1.1/"}


def count(term):
    # Always a quoted phrase; arXiv's Lucene search stems words, so no wildcards are needed.
    term = term.replace("*", "")
    q = f'abs:Gaia AND abs:"{term}"'
    r = requests.get(API, timeout=60, params={"search_query": q, "max_results": 1})
    r.raise_for_status()
    return int(ET.fromstring(r.content).find("os:totalResults", NS).text)


def main():
    rows = []
    total = None
    for label, term in TOPICS.items():
        for attempt in range(4):
            try:
                n = count(label)  # labels are full phrases; arXiv stems plurals
                break
            except Exception as e:
                n = None
                print(f"  {label}: {str(e)[:80]}", flush=True)
                time.sleep(30 * (attempt + 1))
        rows.append({"topic": label, "term": term, "n_papers_with_gaia": n})
        print(f"{label:35s} {n}", flush=True)
        time.sleep(15)  # arXiv API etiquette (>= 3 s); we were rate-limited at 3.5 s
    df = pd.DataFrame(rows).sort_values("n_papers_with_gaia", ascending=False)
    df.to_csv(RESULTS / "competition.csv", index=False)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
