"""Colour behaviour during the fades of the KB-07 leads (Gaia DR4 epoch photometry; ZTF for Gaia19dss).
Robust slope of E(BP-RP) = (BP-RP) - (BP-RP)_baseline against dG, after removing per-transit RP/BP
outliers (|dRP - dG| or |dBP - dG| > 1.0 mag, typical of a neighbour entering the 3.5"x2.1" BP/RP window)
and requiring BP and RP flux_over_error > 8. Bootstrap 1-sigma. Expected slopes for ISM-like dust come
from the Gaia DR4 GSP-Phot A_BP, A_RP, A_G of each source (same passbands + Fitzpatrick 2019 law).
Output scratch/kb07_colour_out.txt"""
import numpy as np, pandas as pd
rng = np.random.default_rng(1)
ids = {"Gaia17akq": 5959498364248569088, "Gaia19apf": 6129723521808742656, "Gaia19dss": 4268452092069152000}
ap = pd.read_parquet("data/cache/kb07_ap_xp.parquet").set_index("source_id")
import sys
SN = float(sys.argv[1]) if len(sys.argv) > 1 else 8.0
out = open(f"scratch/kb07_colour_out_sn{int(SN)}.txt", "w")
for name, sid in ids.items():
    df = pd.read_parquet(f"data/lc/{sid}.parquet").dropna(subset=["g_mag", "bp_mag", "rp_mag"])
    a = ap.loc[sid]
    if a.ag_gspphot > 0.05:
        exp = (a.abp_gspphot - a.arp_gspphot) / a.ag_gspphot
        out.write(f"{name}: GSP-Phot A_G={a.ag_gspphot:.3f} A_BP={a.abp_gspphot:.3f} A_RP={a.arp_gspphot:.3f} "
                  f"A_BP/A_RP={a.abp_gspphot / a.arp_gspphot:.3f} E(BP-RP)/A_G={exp:.3f} A_BP/A_G={a.abp_gspphot/a.ag_gspphot:.3f} A_RP/A_G={a.arp_gspphot/a.ag_gspphot:.3f}\n")
    else:
        out.write(f"{name}: GSP-Phot extinction unphysical (A_G={a.ag_gspphot:.3f}); no source-specific dust slope\n")
    n0 = len(df)
    df = df[(df.bp_flux_over_error > SN) & (df.rp_flux_over_error > SN)].copy()
    g0 = df.g_mag.quantile(0.1)
    base = df[df.g_mag < g0 + 0.15]
    b0, r0, gb = base.bp_mag.median(), base.rp_mag.median(), base.g_mag.median()
    df["dG"], df["dBP"], df["dRP"] = df.g_mag - gb, df.bp_mag - b0, df.rp_mag - r0
    bad = ((df.dRP - df.dG).abs() > 1.0) | ((df.dBP - df.dG).abs() > 1.0)
    df = df[~bad]
    df["E"] = df.dBP - df.dRP
    x, y = df.dG.values, df.E.values
    sl = np.polyfit(x, y, 1)[0]
    bs = [np.polyfit(x[i], y[i], 1)[0] for i in (rng.integers(0, len(x), len(x)) for _ in range(2000))]
    deep = df[df.dG > 0.6]
    out.write(f"  N epochs {n0} -> {len(df)} after S/N>8 and outlier cut ({int(bad.sum())} outliers); baseline G={gb:.2f} BP-RP={b0 - r0:.3f}; max dG used={x.max():.2f}\n")
    yr = df.dRP.values
    bsr = [np.polyfit(x[i], yr[i], 1)[0] for i in (rng.integers(0, len(x), len(x)) for _ in range(2000))]
    out.write(f"  slope dE(BP-RP)/dG = {sl:.3f} +- {np.std(bs):.3f}; slope dBP/dG={np.polyfit(x, df.dBP, 1)[0]:.3f} dRP/dG={np.polyfit(x, yr, 1)[0]:.3f} +- {np.std(bsr):.3f}\n")
    if len(deep):
        out.write(f"  epochs with dG>0.6: N={len(deep)} median dG={deep.dG.median():.2f} median E(BP-RP)={deep.E.median():.3f} median dBP/dRP={(deep.dBP / deep.dRP).median():.2f}\n")
# ZTF Gaia19dss: colour vs brightness, split by epoch and by g S/N
z = pd.read_csv("data/ztf/4268452092069152000.csv")
z = z[z.catflags == 0]
out.write(f"\nGaia19dss ZTF oids: {z.groupby(['oid','filtercode']).size().to_dict()}\n")
z["night"] = z.mjd.round()
g = z[z.filtercode == "zg"].groupby("night").agg(g=("mag", "median"), ge=("magerr", "median"))
r = z[z.filtercode == "zr"].groupby("night").agg(r=("mag", "median"), re=("magerr", "median"))
p = g.join(r, how="inner")
p["gr"] = p.g - p.r
p["phase"] = np.select([p.index < 58640, p.index < 60580], ["pre-fade 2018-19", "low 2019-24"], "recovered 2024-25")
out.write(p.groupby("phase").agg(n=("gr", "size"), r=("r", "median"), g=("g", "median"), gr=("gr", "median"), ge=("ge", "median")).round(3).to_string() + "\n")
hi = p[p.ge < 0.1]
out.write(f"paired nights with g err<0.1: {len(hi)}; slope dg/dr={np.polyfit(hi.r, hi.g, 1)[0]:.3f}; r range {hi.r.min():.2f}-{hi.r.max():.2f}\n")
out.write(f"ZTF median g magerr by phase: {p.groupby('phase').ge.median().round(3).to_dict()}\n")
out.close()
print("DONE")
