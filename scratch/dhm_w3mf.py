"""Matched-filter version of the W3 image check (W3 PSF FWHM ~6.5"): smooth the cached cutout with
the PSF, then compare the smoothed value at the Gaia position with the smoothed values at 500 random
positions (the empirical background distribution, including structured plane emission)."""
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter

RA, DEC = 256.204945, -53.388524
h = fits.open("data/cache/dhm_w3.fits")[0]
img, w = h.data.astype(float), WCS(h.header)
px, py = w.world_to_pixel_values(RA, DEC)
sig = 6.5 / 2.355 / 1.375
sm = gaussian_filter(img - np.median(img), sig)
ny, nx = sm.shape
t = sm[int(round(float(py))), int(round(float(px)))]
yy, xx = np.mgrid[0:ny, 0:nx]
loc = np.hypot(xx - px, yy - py) * 1.375 < 4  # best value within 4" (astrometric slack)
tmax = sm[loc].max()
rng = np.random.default_rng(4)
far = np.hypot(xx - px, yy - py) * 1.375 > 15
cand = np.flatnonzero(far.ravel())
bg = sm.ravel()[rng.choice(cand, 500, replace=False)]
mad = 1.4826 * np.median(np.abs(bg - np.median(bg)))
print(f"smoothed at target {t:.3g} (best within 4\": {tmax:.3g}); background median {np.median(bg):.3g}, "
      f"robust sd {mad:.3g}")
print(f"target S/N {(t - np.median(bg)) / mad:.1f} (best-in-4\": {(tmax - np.median(bg)) / mad:.1f}); "
      f"fraction of random positions >= target: {np.mean(bg >= t):.3f}, >= best-in-4\": {np.mean(bg >= tmax):.3f}")
print("DONE")
