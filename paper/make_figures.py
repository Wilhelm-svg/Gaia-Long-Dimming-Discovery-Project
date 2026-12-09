"""Figures for the paper, built only from committed result files and the local DR4 caches (no new selections).
Every number a figure shows is also written to paper/figure_numbers.txt so the text can be checked against it.
Usage (from the repository root): .venv/Scripts/python.exe paper/make_figures.py"""
import sys
from pathlib import Path

import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import fisher_exact, ks_2samp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from amrf_dr4 import amrf_limits  # noqa: E402
from tap import DATA, RESULTS, query  # noqa: E402

FIG = ROOT / "paper" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
NUM = []
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.labelsize": 9, "legend.fontsize": 7.5,
                     "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
                     "savefig.dpi": 300, "savefig.bbox": "tight"})
C3, C1, CM = "#c0392b", "#555555", "#1f6fb2"


def note(s):
    NUM.append(s)
    print(s, flush=True)


a = pd.read_parquet(DATA / "dr4_nss_astro.parquet")
mm = pd.read_parquet(DATA / "dr4_nss_masses.parquet").drop_duplicates("source_id")[["source_id", "m1"]]

# ---------------------------------------------------------------- Fig. 1: AMRF eccentricity signal vs host mass
grid = np.linspace(0.12, 1.6, 149)
lim = np.array([amrf_limits(x) for x in grid])
a_single = lambda x: np.interp(x, grid, lim[:, 0])  # noqa: E731
q = a[(a.solution_type == "Orbital") & (a.significance >= 20) & (a.parallax / a.parallax_error >= 10)
      & a.period.between(50, 1500)].merge(mm, on="source_id")
q = q[q.m1.between(0.15, 1.4) & q.eccentricity.notna()].copy()
q["A"] = q.semi_major_axis / q.parallax * q.m1 ** (-1 / 3) * (q.period / 365.25) ** (-2 / 3)
cls1 = q[q.A <= a_single(q.m1)]
iii = pd.concat([pd.read_csv(RESULTS / f, usecols=["source_id", "m1", "period", "eccentricity"])
                 for f in ("amrf_dr4_novelty.csv", "amrf_dr4_mdw_novelty.csv")]).drop_duplicates("source_id")
iii = iii[iii.period.between(50, 1500)]
edges = np.round(np.arange(0.1, 1.41, 0.1), 2)
rows = []
for lo, hi in zip(edges[:-1], edges[1:]):
    e3 = iii[iii.m1.between(lo, hi, inclusive="left")].eccentricity.dropna()
    e1 = cls1[cls1.m1.between(lo, hi, inclusive="left")].eccentricity
    if len(e3) < 30 or len(e1) < 30:
        continue
    rows.append(dict(m=(lo + hi) / 2, n3=len(e3), med3=e3.median(), c3=(e3 < 0.1).mean(), n1=len(e1), med1=e1.median(),
                     c1=(e1 < 0.1).mean(), p=ks_2samp(e3, e1).pvalue,
                     s3=1.2533 * e3.std() / np.sqrt(len(e3)), sc3=np.sqrt((e3 < 0.1).mean() * (1 - (e3 < 0.1).mean()) / len(e3))))
t = pd.DataFrame(rows)
note("Fig1 AMRF by host mass (robust class III vs class I, P 50-1500 d):\n" + t.round(4).to_string(index=False))
fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.6), sharex=True)
ax[0].errorbar(t.m, t.med3, yerr=t.s3, fmt="o", color=C3, ms=4, label="robust AMRF class III")
ax[0].plot(t.m, t.med1, "s--", color=C1, ms=3.5, label="class I, same host-mass bin")
ax[0].set_ylabel("median eccentricity")
ax[1].errorbar(t.m, t.c3, yerr=t.sc3, fmt="o", color=C3, ms=4)
ax[1].plot(t.m, t.c1, "s--", color=C1, ms=3.5)
ax[1].set_ylabel(r"fraction with $e<0.1$")
for x in ax:
    x.axvline(0.8, color="k", lw=0.7, ls=":")
    x.set_xlabel(r"host mass $\mathcal{M}_1$ (DPAC) [$M_\odot$]")
h, lab = ax[0].get_legend_handles_labels()
fig.legend(h, lab, loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.04))
for x, yl in zip(ax, (0.55, 0.30)):
    x.text(0.79, yl, "tier A $\\leftarrow$", transform=x.get_xaxis_transform(), fontsize=7, ha="right")
    x.text(0.81, yl, "$\\rightarrow$ tier C", transform=x.get_xaxis_transform(), fontsize=7, ha="left")
fig.savefig(FIG / "fig_amrf_hostmass.pdf")
plt.close(fig)

# ---------------------------------------------------------------- Fig. 2: circular orbits of WD and sdB hosts
wd = pd.read_csv(RESULTS / "wd_orbits_vet.csv")
wd = wd[(wd.solution_type == "Orbital") & wd.period.between(50, 2000)].eccentricity.dropna()
sdb = pd.read_csv(RESULTS / "sdb_wide_orbits.csv")
sdb = sdb[sdb.period.between(300, 2000)].eccentricity.dropna()
# Baseline matched to the hosts in log period and log significance: 20 random DR4 Orbital solutions per host orbit,
# drawn from the same (log P, log significance) cell, so the comparison is not driven by period or orbit quality.
base = a[(a.solution_type == "Orbital") & a.eccentricity.notna() & (a.significance > 0)].copy()
pe, se = np.linspace(np.log10(50), np.log10(2000), 9), np.linspace(0, 4, 17)
base["cell"] = list(zip(np.digitize(np.log10(base.period), pe), np.digitize(np.log10(base.significance), se)))
cells = base.groupby("cell").indices
rng_m = np.random.default_rng(2026)


def matched(hosts, k=20):
    hc = list(zip(np.digitize(np.log10(hosts.period), pe), np.digitize(np.log10(hosts.significance), se)))
    idx = [rng_m.choice(cells[c], size=k, replace=len(cells[c]) < k) for c in hc]
    return base.eccentricity.to_numpy()[np.concatenate(idx)]


wdf = pd.read_csv(RESULTS / "wd_orbits_vet.csv")
wdf = wdf[(wdf.solution_type == "Orbital") & wdf.period.between(50, 2000) & wdf.eccentricity.notna()]
sdf = pd.read_csv(RESULTS / "sdb_wide_orbits.csv")
sdf = sdf[sdf.period.between(300, 2000) & sdf.eccentricity.notna()]
assert len(wdf) == len(wd) and len(sdf) == len(sdb)
bw, bs = pd.Series(matched(wdf)), pd.Series(matched(sdf))
fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.5), sharey=True)
for x, s, b, lab, rng in ((ax[0], wd, bw, "white-dwarf hosts", "50-2000 d"), (ax[1], sdb, bs, "hot-subdwarf hosts", "300-2000 d")):
    for d, c, ls, l in ((s, C3, "-", f"{lab} (n={len(s)})"), (b, C1, "--", f"DR4 Orbital, matched in $P$ and significance")):
        v = np.sort(d.to_numpy())
        x.step(v, np.arange(1, len(v) + 1) / len(v), where="post", color=c, ls=ls, label=l)
    p = ks_2samp(s, b).pvalue
    note(f"Fig2 {lab}: n {len(s)}, median e {s.median():.3f} (e<0.1 {(s < 0.1).mean():.2f}) vs baseline {b.median():.3f} "
         f"({(b < 0.1).mean():.2f}); KS p {p:.1e}")
    x.set_xlabel("eccentricity")
    x.legend(loc="lower right", frameon=False)
    x.set_xlim(0, 0.9)
ax[0].set_ylabel("cumulative fraction")
fig.savefig(FIG / "fig_wd_sdb_ecc.pdf")
plt.close(fig)

# ---------------------------------------------------------------- Fig. 3: triple orbit alignment (same cached queries as #79c)
c = pd.read_csv(RESULTS / "triples_dr4.csv")
c = c[c.outer_type == "Orbital"]
b = a[(a.solution_type == "Orbital") & (a.significance >= 20) & (a.parallax / a.parallax_error >= 10)
      & a.period.between(c.p_out.min(), c.p_out.max()) & ~a.source_id.isin(c.source_id)].sample(6000, random_state=79)


def incl(ids, tag):
    ids = list(ids)
    return pd.concat([query("SELECT source_id, inclination FROM gaiadr4.nss_two_body_orbit WHERE solution_type = 'Orbital' AND source_id IN ("
                            + ",".join(map(str, ids[i:i + 1999])) + ")", name=f"t79c_{tag}_{i}_{len(ids)}") for i in range(0, len(ids), 1999)])


ci = c.merge(incl(c.source_id.unique(), "c"), on="source_id")
bi = b[["source_id", "period"]].merge(incl(b.source_id, "b"), on="source_id")
fig, ax = plt.subplots(figsize=(3.4, 2.6))
bins = np.linspace(0, 1, 11)
for d, col, ls, lab in ((bi, C1, "--", "baseline Orbital"), (ci[ci.inner_type == "SB1"], CM, "-.", "SB1 inner + astrometric outer"),
                        (ci[ci.inner_type == "EB"], C3, "-", "eclipsing inner + astrometric outer")):
    x = np.abs(np.cos(np.radians(d.inclination.dropna())))
    h, _ = np.histogram(x, bins)
    ax.step(bins, np.r_[h, h[-1]] / len(x) / 0.1, where="post", color=col, ls=ls, label=f"{lab} (n={len(x)})")
    k = (x < 0.3).sum()
    note(f"Fig3 {lab}: {k}/{len(x)} = {k / len(x):.3f} with |cos i_out| < 0.3")
xe = np.abs(np.cos(np.radians(ci[ci.inner_type == 'EB'].inclination.dropna())))
xb = np.abs(np.cos(np.radians(bi.inclination.dropna())))
note(f"Fig3 Fisher p (EB vs baseline, one-sided): {fisher_exact([[(xe < .3).sum(), (xe >= .3).sum()], [(xb < .3).sum(), (xb >= .3).sum()]], alternative='greater')[1]:.1e}")
ax.axhline(1, color="k", lw=0.5, ls=":")
ax.set_xlabel(r"$|\cos i_{\rm out}|$")
ax.set_ylabel("probability density")
ax.legend(frameon=False, loc="upper right", fontsize=6.5)
ax.set_ylim(0, 2.3)
fig.savefig(FIG / "fig_triples_alignment.pdf")
plt.close(fig)

# ---------------------------------------------------------------- Fig. 4: phase-locked Gaia RVs for the eight L3 systems
import gaia_bulk  # noqa: E402
from gaia_time import dr4_tperi_to_gaia  # noqa: E402
from phase_rvtest import shape  # noqa: E402
from rv_epochs import COLS, OUT, clean, epochs  # noqa: E402

L3 = [5190216502588253568, 3091265538355830144, 3482386700806834304, 4544483906394740864,
      3296421282678681344, 4481997904678998912, 6175206194670145024, 6125227275168177792]
pr = pd.read_csv(RESULTS / "phase_rvtest.csv", dtype={"source_id": "int64"})
pr = pr[pr.source_id.isin(L3)].drop_duplicates("source_id").set_index("source_id")
d28 = pd.read_csv(RESULTS / "dark28.csv", dtype={"source_id": "int64"}).set_index("source_id")
got = gaia_bulk.fetch(L3, cols=COLS, outdir=OUT, product="rv_single")
fig, axs = plt.subplots(4, 2, figsize=(7.0, 7.6), sharex=True)
for axx, sid in zip(axs.flat, L3):
    r = pr.loc[sid]
    d = clean(got[sid])
    tt, vv, ee = (d[k].to_numpy(float) for k in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
    tt, vv, ee = epochs(tt, vv, ee)
    tp = dr4_tperi_to_gaia(r.t_periastron)
    ph = ((tt - tp) / r.period) % 1.0
    tg = np.linspace(0, 1, 400)
    sg = shape(tp + tg * r.period, r.period, r.eccentricity, tp, r.arg_periastron)
    sgn = np.sign(r.K)
    axx.errorbar(ph, vv - r.gamma, yerr=ee, fmt="o", ms=2.5, color="k", elinewidth=0.6, capsize=0)
    axx.plot(tg, sgn * r.K_pred * sg, color=C3, lw=1.2, label="dark-companion prediction (no free amplitude)")
    axx.plot(tg, r.K * sg, color=CM, lw=0.8, ls="--", label="phase-locked fit")
    axx.text(0.02, 0.96, f"Gaia DR4 {sid}\n$P$={r.period:.0f} d, $e$={r.eccentricity:.2f}, "
             f"$M_2$={d28.loc[sid, 'M2_dark']:.2f} $M_\\odot$", transform=axx.transAxes, va="top", fontsize=6.3,
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0))
    note(f"Fig4 {sid}: n {len(vv)}, P {r.period:.1f}, e {r.eccentricity:.3f}, K {abs(r.K):.1f}+-{r.sK:.1f}, "
         f"K_pred {r.K_pred:.1f}, ratio {r.ratio:.2f}, snr {r.snr:.1f}, chi2_red {r.chi2_red:.2f}, M2_dark {d28.loc[sid, 'M2_dark']:.2f}, "
         f"m1 {d28.loc[sid, 'm1_used']:.2f}, G {d28.loc[sid, 'gmag']:.2f}, p_null {d28.loc[sid, 'p_null']:.1e}")
    lim_ = 1.25 * max(r.K_pred, np.max(np.abs(vv - r.gamma) + ee))
    axx.set_ylim(-lim_, 1.75 * lim_)  # head room for the two-line label
for x in axs[-1]:
    x.set_xlabel("orbital phase (from astrometric $T_{\\rm p}$)")
for x in axs[:, 0]:
    x.set_ylabel(r"$v_r-\gamma$ [km s$^{-1}$]")
h, lab = axs[0, 0].get_legend_handles_labels()
fig.legend(h, lab, loc="upper center", ncol=2, frameon=False, fontsize=7, bbox_to_anchor=(0.5, 0.925))
fig.subplots_adjust(hspace=0.08, wspace=0.18, top=0.9)
fig.savefig(FIG / "fig_l3_rv.pdf")
plt.close(fig)

# ---------------------------------------------------------------- Fig. 5: GALEX NUV for M-dwarf hosts
uv = pd.read_csv(RESULTS / "verify_uv_mdwarf.csv")
note("Fig5 sets: " + uv.groupby("set").agg(n=("source_id", "size"), det=("det", "sum")).to_string())
fig, ax = plt.subplots(figsize=(3.4, 2.7))
for s, lab, kw in (("baseline", "class-I M dwarfs, matched in $G$ and colour",
                     dict(s=16, marker="s", facecolor="none", edgecolor=C1, lw=0.8)),
                    ("candidate", "AMRF tier-A M-dwarf hosts", dict(s=10, marker="o", color=C3))):
    d = uv[(uv.set == s) & uv.nuv_g.notna()]
    ax.scatter(d.bp_rp, d.nuv_g, label=f"{lab}: {len(d)}/{int((uv.set == s).sum())} detected", **kw)
ax.invert_yaxis()
ax.set_xlabel(r"$G_{\rm BP}-G_{\rm RP}$")
ax.set_ylabel(r"$NUV-G$")
ax.legend(frameon=False, fontsize=6.5, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=1)
fig.savefig(FIG / "fig_uv_mdwarf.pdf")
plt.close(fig)

# ---------------------------------------------------------------- Fig. 6: dark-companion masses vs period
d28 = d28.reset_index()
fig, ax = plt.subplots(figsize=(3.4, 2.6))
l3 = d28.source_id.isin(L3)
ax.scatter(d28.period[~l3], d28.M2_dark[~l3], s=14, facecolor="none", edgecolor=C1, lw=0.8, label="phase-locked, not L3")
ax.scatter(d28.period[l3], d28.M2_dark[l3], s=22, color=C3, label="L3 (this work)")
ax.axhspan(1.38, 1.40, color="0.85", lw=0)
ax.text(12, 1.392, "maximum WD mass", fontsize=6.5, va="center")
ax.set_xscale("log")
ax.set_xlabel("orbital period [d]")
ax.set_ylabel(r"$M_2$ (dark companion) [$M_\odot$]")
ax.set_ylim(1.27, 1.75)
ax.legend(frameon=False, loc="upper left", fontsize=6.5)
fig.savefig(FIG / "fig_dark_mass_period.pdf")
plt.close(fig)
note(f"Fig6 dark28 M2 range {d28.M2_dark.min():.2f}-{d28.M2_dark.max():.2f}, P range {d28.period.min():.1f}-{d28.period.max():.1f}")

# ---------------------------------------------------------------- Fig. 7: AMRF signal vs host colour (R1) and kinematic age (#101)
ic = pd.concat([pd.read_csv(RESULTS / f, usecols=["source_id", "bp_rp", "period", "eccentricity"])
                for f in ("amrf_dr4_novelty.csv", "amrf_dr4_mdw_novelty.csv")]).drop_duplicates("source_id")
ic = ic[ic.period.between(50, 1500) & ic.bp_rp.notna() & ic.eccentricity.notna()]
ce = [0.5, 0.7, 0.9, 1.05, 1.2, 1.4, 1.7, 2.2, 3.5]
ic["cb"] = pd.cut(ic.bp_rp, ce)
gc = ic.groupby("cb", observed=True).eccentricity.agg(n="size", circ=lambda e: (e < 0.1).mean())
vt = pd.read_csv(RESULTS / "amrf_vtan.csv")
vb = [0, 30, 60, 100, 150, 200, 300, 600]
vt["vb"] = pd.cut(vt.vtan, vb)
gv = vt.groupby("vb", observed=True).iii.agg(n="size", f="mean")
note("Fig7 colour bins:\n" + gc.round(3).to_string() + "\nFig7 v_tan bins:\n" + gv.round(4).to_string())
fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.5))
xc = [(iv.left + iv.right) / 2 for iv in gc.index]
ax[0].errorbar(xc, gc.circ, yerr=np.sqrt(gc.circ * (1 - gc.circ) / gc.n), fmt="o", color=C3, ms=4)
ax[0].set_xlabel(r"host colour $G_{\rm BP}-G_{\rm RP}$")
ax[0].set_ylabel(r"class III with $e<0.1$")
xv = [(iv.left + iv.right) / 2 for iv in gv.index]
ax[1].errorbar(xv, gv.f, yerr=np.sqrt(gv.f * (1 - gv.f) / gv.n), fmt="o", color=C3, ms=4)
ax[1].set_xscale("log")
ax[1].xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
ax[1].set_xticks([10, 30, 100, 300])
ax[1].set_xticklabels(["10", "30", "100", "300"])
ax[1].set_xlabel(r"$v_{\rm tan}$ [km s$^{-1}$]")
ax[1].set_ylabel("class-III fraction of orbits")
fig.subplots_adjust(wspace=0.32)
fig.savefig(FIG / "fig_amrf_colour_vtan.pdf")
plt.close(fig)

(ROOT / "paper" / "figure_numbers.txt").write_text("\n".join(NUM) + "\n", encoding="utf-8")
print("DONE")
