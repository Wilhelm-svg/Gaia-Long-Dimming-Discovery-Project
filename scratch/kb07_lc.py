"""Summarise cached Gaia DR4 epoch photometry for the three KB-07 leads.
Gaia time = BJD(TCB) - 2455197.5. Prints per-transit G, BP, RP, BP-RP, and a
linear fit of dBP and dRP vs dG (mag) relative to the bright baseline."""
import numpy as np, pandas as pd
ids = {"Gaia17akq": 5959498364248569088, "Gaia19apf": 6129723521808742656, "Gaia19dss": 4268452092069152000}
for name, sid in ids.items():
    df = pd.read_parquet(f"data/lc/{sid}.parquet").sort_values("g_obs_time")
    t = df.g_obs_time + 2455197.5 - 2400000.5  # MJD
    df["mjd"] = t
    df["date"] = pd.to_datetime(t + 2400000.5 - 2440587.5, unit="D").dt.strftime("%Y-%m-%d")
    df["bprp"] = df.bp_mag - df.rp_mag
    print("=====", name, sid, "N=", len(df))
    with pd.option_context("display.width", 200, "display.max_rows", 300):
        print(df[["date", "g_mag", "g_flux_over_error", "bp_mag", "rp_mag", "bprp", "bp_flux_over_error", "rp_flux_over_error", "transit_proc_flags"]].round(3).to_string(index=False))
    ok = df.dropna(subset=["bp_mag", "rp_mag", "g_mag"])
    ok = ok[(ok.bp_flux_over_error > 5) & (ok.rp_flux_over_error > 5)]
    gb = ok.g_mag.quantile(0.1)
    base = ok[ok.g_mag < gb + 0.15]
    b0, r0, g0 = base.bp_mag.median(), base.rp_mag.median(), base.g_mag.median()
    dG, dB, dR = ok.g_mag - g0, ok.bp_mag - b0, ok.rp_mag - r0
    if len(ok) > 3 and dG.max() > 0.3:
        sB = np.polyfit(dG, dB, 1)[0]; sR = np.polyfit(dG, dR, 1)[0]
        sC = np.polyfit(dG, ok.bprp, 1)[0]
        deep = ok[dG > 0.5 * dG.max()]
        ratio = ((deep.bp_mag - b0) / (deep.rp_mag - r0)).median()
        print(f"baseline G={g0:.2f} BP={b0:.2f} RP={r0:.2f} BP-RP={b0-r0:.2f}; max dG={dG.max():.2f}")
        print(f"slopes dBP/dG={sB:.2f} dRP/dG={sR:.2f} d(BP-RP)/dG={sC:.3f}; median dBP/dRP in deep half={ratio:.2f} (N={len(deep)})")
    print("G range", df.g_mag.min().round(2), df.g_mag.max().round(2))
