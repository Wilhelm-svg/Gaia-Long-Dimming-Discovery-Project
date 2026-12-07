"""Columns for the astrometric triage (#54): DR4 astrometric orbits (Orbital, AstroSpectroSB1) from
NssTwoBodyOrbit and all of NssMasses. Saved to data/dr4_nss_astro.parquet and data/dr4_nss_masses.parquet."""
import sys
sys.path.insert(0, "src")
import gaia_bulk

gaia_bulk.PRODUCTS["NssMasses"] = ("https://cdn.gea.esac.esa.int/Gaia/gdr4/Non-single_stars/NssMasses/",
                                   gaia_bulk.CACHE / "gdr4_NssMasses_files.txt", None)
m = gaia_bulk.scan("NssMasses", ["source_id", "m1", "m1_lower", "m1_upper", "m2", "m2_lower", "m2_upper", "fluxratio",
                                 "combination_method", "m1_ref", "flag"], lambda t: t.source_id > 0, "nss_masses", workers=32)
m.to_parquet("data/dr4_nss_masses.parquet", index=False)
print(f"NssMasses: {len(m):,} rows", flush=True)
print(m.combination_method.value_counts().head(20).to_string(), flush=True)
COLS = ["source_id", "solution_type", "ra", "dec", "parallax", "parallax_error", "period", "period_error", "eccentricity",
        "semi_major_axis", "semi_major_axis_error", "ref_flux_g", "significance", "gof"]
a = gaia_bulk.scan("NssTwoBodyOrbit", COLS, lambda t: t.solution_type.isin(["Orbital", "AstroSpectroSB1"]), "nss_astro", workers=32)
a.to_parquet("data/dr4_nss_astro.parquet", index=False)
print(f"astrometric orbits: {len(a):,} rows, {a.source_id.nunique():,} sources")
print("DONE")
