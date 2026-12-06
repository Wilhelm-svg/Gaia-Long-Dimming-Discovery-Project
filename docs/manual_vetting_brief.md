# Manual vetting brief (for a human or sub-agent reviewer)

Goal: decide whether each lead is ALREADY KNOWN in the literature. This is checklist item 1, which our scripts cannot fully do while SIMBAD is unreachable.

For each lead (Gaia DR4 source_id, RA, Dec in degrees, J2016-2017 epoch):
1. Search the AAVSO VSX web/API within 30" (https://vsx.aavso.org/index.php?view=api.list&ra=..&dec=..&radius=0.0083&format=json).
2. Search the ASAS-SN V3 cone (https://asassn-v3.ifa.hawaii.edu/v3/stars/cone?ra=..&dec=..&r=10).
3. Search the web and arXiv for the coordinates in sexagesimal (e.g. "J005328.34+564020.9"), for the Gaia DR3 id (DR3 ids often equal DR4 ids for bright stars), and for any 2MASS/TYC name found.
4. Try SIMBAD (https://simbad.cds.unistra.fr/simbad/ or https://simbad.harvard.edu/) if reachable.
5. Report, for each source: known names; known variability type; any paper or catalogue mentioning it (with URL); and the verdict **KNOWN / NOT FOUND / UNREACHABLE**.

Rules: report only what you actually found, with the URL. "Not found" means every listed service was queried and returned nothing. If a service failed, say which one failed.
