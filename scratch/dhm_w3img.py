"""Image-level check of Gaia20dhm's AllWISE W3 detection: is there a point source at the Gaia position,
or only structured background? AllWISE Atlas W3 cutout (IRSA IBE), then
  - peak S/N at the target in a 2.75-pixel (~7.6") box vs the robust rms of the cutout,
  - centroid offset of the brightest pixel within 6" from the Gaia position,
  - the same peak S/N at 200 random positions (how often background alone gives such a peak).
Writes data/cache/dhm_w3.fits and scratch/dhm_w3.png."""
import io
import sys

import numpy as np
import requests
from astropy.io import fits
from astropy.wcs import WCS

RA, DEC = 256.204945, -53.388524
IBE = "https://irsa.ipac.caltech.edu/ibe"
r = requests.get(f"{IBE}/search/wise/allwise/p3am_cdd", params={"POS": f"{RA},{DEC}", "columns": "coadd_id,band",
                 "where": "band=3"}, timeout=120)
print(r.status_code, r.text[:400].replace("\n", " | "))
lines = r.text.splitlines()
names = [c.strip() for c in next(l for l in lines if l.startswith("|")).strip("|").split("|")]
row = next(l for l in lines if l.strip() and not l.startswith(("\\", "|"))).split()
cid = row[names.index("coadd_id")]
print("coadd", cid)
u = (f"{IBE}/data/wise/allwise/p3am_cdd/{cid[:2]}/{cid[:4]}/{cid}/{cid}-w3-int-3.fits"
     f"?center={RA},{DEC}&size=120arcsec&gzip=false")
x = requests.get(u, timeout=300)
print("cutout", x.status_code, len(x.content))
open("data/cache/dhm_w3.fits", "wb").write(x.content)
h = fits.open(io.BytesIO(x.content))[0]
img, w = h.data.astype(float), WCS(h.header)
px, py = w.world_to_pixel_values(RA, DEC)
scale = abs(h.header.get("CDELT1", h.header.get("CD1_1", 1.375 / 3600))) * 3600
print("pixel scale", round(scale, 3), "arcsec; target pixel", round(float(px), 1), round(float(py), 1))
med = np.median(img)
rms = 1.4826 * np.median(np.abs(img - med))


def peak(xc, yc, rad=6.0):
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    m = np.hypot(xx - xc, yy - yc) * scale < rad
    k = np.argmax(np.where(m, img, -np.inf))
    j, i = np.unravel_index(k, img.shape)
    return (img[j, i] - med) / rms, np.hypot(i - xc, j - yc) * scale


s, off = peak(px, py)
print(f"target: peak S/N {s:.1f}, brightest pixel {off:.1f}\" from Gaia position")
rng = np.random.default_rng(3)
ny, nx = img.shape
bg = [peak(rng.uniform(8, nx - 8), rng.uniform(8, ny - 8))[0] for _ in range(200)]
print(f"random positions: peak S/N median {np.median(bg):.1f}, 95th pct {np.percentile(bg, 95):.1f}, "
      f"fraction >= target {np.mean(np.array(bg) >= s):.3f}")
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.imshow(img - med, origin="lower", cmap="gray", vmin=-2 * rms, vmax=8 * rms)
    plt.plot(px, py, "r+", ms=14)
    plt.title(f"Gaia20dhm AllWISE W3 {cid}")
    plt.savefig("scratch/dhm_w3.png", dpi=110)
except Exception as e:
    print("plot failed", e)
print("DONE")
