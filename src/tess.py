"""TESS full-frame-image photometry from TESScut cutouts (MAST), as an independent instrument.

Simple aperture photometry, copied from standard practice (e.g. eleanor/lightkurve style):
  - target aperture: the 2x2 pixels nearest the target position (21" pixels, so blends are common);
  - background: median of pixels in the outer ring of the cutout, per cadence;
  - control apertures: 2x2 boxes at four positions 4 px from the target; a real event changes the
    target aperture but not the controls, while scattered light or pointing jitter moves both.
Cadences with QUALITY != 0 are dropped. Cutouts are cached in data/tess/<source_id>_s<sector>.fits.
This measures relative aperture flux: dilution by neighbours means a fade of the target appears
shallower in TESS. TESS is blind for G > ~17 per cadence, so bin before judging.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from tap import DATA

TDIR = DATA / "tess"


def cutouts(source_id, ra, dec, size=15):
    """Return {sector: (time_btjd, flux_cube, quality, wcs)}; downloads each available sector once."""
    import astropy.units as u
    from astropy.coordinates import SkyCoord
    from astropy.io import fits
    from astropy.wcs import WCS
    from astroquery.mast import Tesscut
    TDIR.mkdir(parents=True, exist_ok=True)
    c = SkyCoord(ra, dec, unit="deg")
    have = sorted(TDIR.glob(f"{source_id}_s*.fits"))
    if not have:
        sectors = Tesscut.get_sectors(coordinates=c)["sector"].tolist()
        for s in sectors:
            hl = Tesscut.get_cutouts(coordinates=c, size=size, sector=int(s))
            if hl:
                hl[0].writeto(TDIR / f"{source_id}_s{int(s):03d}.fits", overwrite=True)
        have = sorted(TDIR.glob(f"{source_id}_s*.fits"))
    out = {}
    for f in have:
        with fits.open(f) as h:
            d = h[1].data
            # FITS columns are big-endian; pandas cannot index them, so convert to native float/int
            out[int(f.stem.split("_s")[1])] = (np.asarray(d["TIME"], dtype=np.float64),
                                               np.asarray(d["FLUX"], dtype=np.float64),
                                               np.asarray(d["QUALITY"], dtype=np.int64), WCS(h[2].header))
    return out


def photometry(time, cube, quality, wcs, ra, dec):
    """Background-subtracted 2x2 aperture flux for the target and four control boxes."""
    ny, nx = cube.shape[1:]
    x, y = wcs.all_world2pix(ra, dec, 0)
    x0, y0 = int(np.floor(x)), int(np.floor(y))  # lower-left pixel of the 2x2 box containing the target
    ring = np.zeros((ny, nx), bool)
    ring[:2, :], ring[-2:, :], ring[:, :2], ring[:, -2:] = True, True, True, True
    ok = (quality == 0) & np.isfinite(time)
    bkg = np.nanmedian(cube[:, ring], axis=1)

    def box(xc, yc):
        if not (0 <= xc < nx - 1 and 0 <= yc < ny - 1):
            return np.full(len(time), np.nan)
        return np.nansum(cube[:, yc:yc + 2, xc:xc + 2], axis=(1, 2)) - 4 * bkg

    d = pd.DataFrame({"btjd": time, "target": box(x0, y0), "bkg": bkg})
    for k, (dx, dy) in enumerate([(4, 0), (-4, 0), (0, 4), (0, -4)]):
        d[f"ctrl{k}"] = box(x0 + dx, y0 + dy)
    return d[ok].dropna(subset=["target"]).reset_index(drop=True)


def summarise(d, bin_hours=6.0):
    """Normalised target and control light curves binned to bin_hours."""
    b = (d.btjd // (bin_hours / 24.0)).astype(int)
    g = d.groupby(b).median()
    cols = ["target"] + [c for c in d.columns if c.startswith("ctrl")]
    for c in cols:
        g[c + "_n"] = g[c] / np.nanmedian(g[c])
    return g
