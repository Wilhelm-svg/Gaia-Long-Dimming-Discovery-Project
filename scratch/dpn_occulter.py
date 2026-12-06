"""Gaia19dpn occulter constraints from the alert and DR4 epoch light curves.
1) Event timing (first/last contact brackets) from data/alert_lc/Gaia19dpn.csv.
2) Largest flux gradients between Gaia FoV transits separated by < 0.3 d (DR4 epoch G, BP, RP).
3) Minimum transverse velocity from the edge-crossing bound of Kenworthy & Mamajek 2015 (ApJ 800, 126,
   eq. 1): |dI/dt| <= (2 v sin(theta) / (pi R*)) * (12 - 12u + 3 pi u)/(12 - 4u), so
   v >= pi R* |dI/dt| (12 - 4u) / (2 (12 - 12u + 3 pi u)).
4) Kepler relations for an occulter on a circular orbit around the M dwarf, the occulter length,
   and the minimum period from the absence of a repeat in 2015.0-2024.07.
Output: scratch/dpn_occulter.txt"""
import numpy as np
import pandas as pd

RSUN_KM, AU_KM, GM_SUN = 6.957e5, 1.495979e8, 1.32712e11  # km, km, km^3/s^2
out = open("scratch/dpn_occulter.txt", "w", encoding="utf-8")
p = lambda *a: print(*a, file=out)

# ---- 1) timing from the alert light curve
a = pd.read_csv("data/alert_lc/Gaia19dpn.csv", skiprows=1)
a.columns = ["date", "jd", "mag"]
a = a[pd.to_numeric(a.mag, errors="coerce").notna()].copy()
a["mag"] = a.mag.astype(float)
a["yr"] = 2000.0 + (a.jd - 2451544.5) / 365.25
base = a[(a.jd < 2458550) | (a.jd > 2458900)]
m0, s0 = base.mag.median(), base.mag.std()
p(f"alert LC: {len(a)} good points, {a.yr.min():.2f}-{a.yr.max():.2f}; baseline median {m0:.3f}, rms {s0:.3f} "
  f"(n={len(base)}, excluding 2458550-2458900)")
faint = a[a.mag > m0 + 0.1]
p(f"points > 0.1 mag below baseline: {len(faint)}, JD {faint.jd.min():.2f} to {faint.jd.max():.2f}")
before = a[a.jd < faint.jd.min()].iloc[-1]
after = a[a.jd > faint.jd.max()].iloc[0]
p(f"last normal point before: JD {before.jd:.2f} ({before.date}) mag {before.mag}")
p(f"first normal point after: JD {after.jd:.2f} ({after.date}) mag {after.mag}")
t1_lo, t1_hi = before.jd, faint.jd.min()
t4_lo, t4_hi = faint.jd.max(), after.jd
T_min, T_max = t4_lo - t1_hi, t4_hi - t1_lo
p(f"first contact between JD {t1_lo:.1f} and {t1_hi:.1f} (window {t1_hi - t1_lo:.1f} d); last contact between "
  f"{t4_lo:.2f} and {t4_hi:.2f} ({(t4_hi - t4_lo) * 24:.1f} h)")
p(f"total duration T: {T_min:.0f} to {T_max:.0f} d ({T_min/365.25:.2f}-{T_max/365.25:.2f} yr)")
t_mid = 0.5 * (t1_lo + t4_hi)
ymid = 2000.0 + (t_mid - 2451544.5) / 365.25
p(f"event mid-time ~ JD {t_mid:.0f} = {ymid:.2f}")
dmax = a.mag.max() - m0
p(f"max depth in alert LC: {dmax:.2f} mag")

# ---- 2) gradients from DR4 epochs
d = pd.read_parquet("data/lc/6099341507268272384.parquet").sort_values("g_obs_time")
d["jd"] = d.g_obs_time + 2455197.5
b = d[d.jd < 2458550]
f0 = {k: np.nanmedian(b[f"{k}_flux"]) for k in ("g", "bp", "rp")}
rows = []
dd = d.reset_index(drop=True)
for i in range(len(dd) - 1):
    for j in range(i + 1, len(dd)):
        dt = dd.jd[j] - dd.jd[i]
        if dt > 0.3:
            break
        if dd.jd[i] < 2458550 or dd.jd[i] > 2458860:
            continue
        r = {"jd1": dd.jd[i], "dt_h": dt * 24}
        for k in ("g", "bp", "rp"):
            fa, fb = dd[f"{k}_flux"][i] / f0[k], dd[f"{k}_flux"][j] / f0[k]
            ea, eb = dd[f"{k}_flux_error"][i] / f0[k], dd[f"{k}_flux_error"][j] / f0[k]
            r[f"{k}_I1"], r[f"{k}_I2"] = fa, fb
            r[f"{k}_rate"] = (fb - fa) / (dt * 24)  # per hour, normalised flux
            r[f"{k}_rate_err"] = np.hypot(ea, eb) / (dt * 24)
        rows.append(r)
gr = pd.DataFrame(rows)
gr["g_sig"] = gr.g_rate / gr.g_rate_err
gr = gr.reindex(gr.g_rate.abs().sort_values(ascending=False).index)
pd.set_option("display.width", 250)
p("\nIn-event transit pairs < 0.3 d apart, sorted by |dI/dt| in G (normalised flux per hour):")
p(gr[["jd1", "dt_h", "g_I1", "g_I2", "g_rate", "g_rate_err", "g_sig", "bp_rate", "rp_rate"]].round(4).head(12).to_string(index=False))
n_sig = (gr.g_sig.abs() > 5).sum()
p(f"pairs with |G change| > 5 sigma: {n_sig} of {len(gr)}")

# ---- 3) velocity bound
R_opts = {"FLAME 0.580": 0.580, "FLAME lower 0.541": 0.541, "Mamajek K9V 0.608": 0.608, "GSP-Phot 0.507": 0.507}
u = 0.6  # linear limb darkening, G band, ~3900 K dwarf [UNVERIFIED value]
ld = (12 - 12 * u + 3 * np.pi * u) / (12 - 4 * u)
gmax = gr.g_rate.abs().iloc[0] / 3600.0  # per second
g2 = gr.g_rate.abs().iloc[min(2, len(gr) - 1)] / 3600.0
p(f"\nlimb-darkening factor (u={u}): {ld:.3f}; |dI/dt|max = {gmax*3600:.4f}/h; 3rd largest {g2*3600:.4f}/h")
M = 0.55  # FLAME mass (Msun)
for lab, R in R_opts.items():
    Rkm = R * RSUN_KM
    vmin = np.pi * Rkm * gmax / (2 * ld)
    vmin3 = np.pi * Rkm * g2 / (2 * ld)
    amax = GM_SUN * M / vmin**2 / AU_KM
    Pmax = np.sqrt(amax**3 / M)
    t_cross = 2 * Rkm / vmin / 3600
    p(f"R*={lab}: v_min {vmin:.1f} km/s (from 3rd largest gradient {vmin3:.1f}); stellar-diameter crossing time "
      f"at v_min {t_cross:.1f} h; if circular orbit about the star (M={M}): a <= {amax:.2f} au, P <= {Pmax:.2f} yr")

# ---- 4) occulter size, Kepler, no-repeat period
f_cov = 1 - 10 ** (-0.4 * 1.80)
tau = 0.4 * np.log(10) * 1.80
p(f"\nopaque occulter covering fraction at 1.80 mag depth: {f_cov:.3f}; uniform screen optical depth: tau = {tau:.2f}")
yr0, yr1 = a.yr.min(), a.yr.max()
Tyr = T_min / 365.25
Pnr = max(ymid + Tyr / 2 - yr0, yr1 - ymid + Tyr / 2)
p(f"no repeat of an equal event in {yr0:.2f}-{yr1:.2f}: P > {Pnr:.2f} yr (for strict periodicity)")
for v in (5, 10, 14, 20, 30, 41):
    L = v * T_min * 86400 / AU_KM  # chord length crossed during the event (au), ~ occulter length + 2R*
    a_orb = GM_SUN * M / v**2 / AU_KM
    P = np.sqrt(a_orb**3 / M)
    p(f"  v={v:>3} km/s: chord crossed in T={T_min:.0f} d = {L:.2f} au; circular orbit about the star: a={a_orb:.2f} au, P={P:.1f} yr")
# companion mass needed for a disc of radius L/2 to fit inside 0.3 Hill radii at the orbit set by P = Pnr
for P in (Pnr, 7.0, 10.0):
    a_orb = (M * P**2) ** (1 / 3)
    v = 2 * np.pi * a_orb * AU_KM / (P * 3.15576e7)
    L = v * T_min * 86400 / AU_KM
    rd = L / 2
    m_min = 3 * M * (rd / (0.3 * a_orb)) ** 3
    p(f"  companion on circular orbit P={P:.1f} yr: a={a_orb:.2f} au, v={v:.1f} km/s, chord {L:.2f} au, "
      f"disc radius ~{rd:.2f} au needs m >= {m_min:.3f} Msun ({m_min*1047.6:.0f} M_Jup) for r_disc <= 0.3 R_Hill")
out.close()
