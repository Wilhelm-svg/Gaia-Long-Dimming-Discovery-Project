"""Count, per DR4 data product, which downloaded full texts mention it (body text only, refs excluded).
Output: scratch/dr4_product_grep.txt"""
import os, re, glob
D = os.path.dirname(os.path.abspath(__file__))
PRODUCTS = {
    "epoch_astrometry": r"epoch astrometry|astrometric time series",
    "nss_two_body_orbit": r"nss_two_body_orbit",
    "nss_acceleration/jerk": r"nss_acceleration|JerkColour|acceleration solution",
    "nss_vim_fl (VIM)": r"nss_vim|variability.induced mover|\bVIM\b",
    "nss_resolved_pair": r"nss_resolved_pair|resolved pair",
    "optical_pair": r"optical_pair",
    "epoch_photometry": r"epoch photometry",
    "spurious_signal": r"spurious_signal",
    "vari_summary": r"vari_summary",
    "vari_unsupervised/latent": r"vari_unsupervised|latent space",
    "vari_short_timescale": r"vari_short_timescale|short.timescale",
    "vari_flaring_star": r"vari_flaring|flaring star",
    "vari_compact_companion": r"vari_compact_companion|ellipsoidal",
    "vari_rad_vel_statistics": r"vari_rad_vel_statistics",
    "epoch RVS spectra": r"epoch RVS spectr|epoch spectra",
    "epoch XP spectra": r"epoch XP|epoch BP/RP|XP epoch|epoch RP spectr",
    "ap_xp_epoch": r"ap_xp_epoch",
    "ap_rvs_epoch": r"ap_rvs_epoch",
    "ap_emission / H-alpha": r"ap_emission|H.alpha|H\u03b1",
    "OA / oa_neuron (outliers SOM)": r"oa_neuron|outlier analysis|\bOA\b module|Apsis OA",
    "gaia_source_environment (SEAPipe)": r"gaia_source_environment|SEAPipe",
    "residual images": r"residual image",
    "diffuse light images": r"diffuse light",
    "crowded_field_*": r"crowded_field|crowded.field",
    "epoch_image (SIF/ windows)": r"epoch_image|epoch image",
    "science_alerts": r"science_alerts|science alert|Gaia alert",
    "alerts_mixedin": r"alerts_mixedin|mixed.in",
    "onboard_detection_*": r"onboard_detection|on-board detection|object log",
    "bam_observation": r"bam_observation|BAM",
    "sso_*": r"sso_|asteroid",
    "interstellar_medium (DIB)": r"interstellar_medium|DIB",
    "gaia_crf4 / quasars": r"CRF4|qso_candidates",
    "galaxy_candidates morphology": r"galaxy_candidates|host galax",
    "commanded_scan_law": r"commanded_scan_law|scanning law",
    "dr3_neighbourhood": r"dr3_neighbourhood",
}
rows = []
for name, rx in PRODUCTS.items():
    hits = []
    for fn in sorted(glob.glob(os.path.join(D, "dr4_fulltext", "*.txt"))):
        t = open(fn, encoding="utf-8").read()
        body = t.rsplit(" References ", 1)[0]
        n = len(re.findall(rx, body))
        if n >= 3:  # >=3 mentions ~ actually used, not just name-dropped
            hits.append(f"{os.path.basename(fn)[:-4]}({n})")
    rows.append(f"{name}: {len(hits)} papers >=3 mentions: {' '.join(hits)}")
open(os.path.join(D, "dr4_product_grep.txt"), "w", encoding="utf-8").write("\n".join(rows))
print("DONE")
