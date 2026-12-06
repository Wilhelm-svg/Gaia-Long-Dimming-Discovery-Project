"""Unsupervised random-forest weirdness of Gaia alert light curves (trial #41).

Method copied from Baron & Poznanski (2017, MNRAS 465, 4530), who used it to find the most unusual
SDSS galaxy spectra, building on Shi & Horvath (2006):
  1. synthetic data: every feature drawn independently from its own marginal distribution, which
     keeps the 1-D distributions and destroys the correlations between features;
  2. a random forest learns to separate real rows from synthetic rows, so its trees encode the
     structure (correlations) of the real data;
  3. similarity of two real objects = fraction of trees in which they land in the same leaf;
  4. weirdness of an object = mean (1 - similarity) to all real objects.
Objects that do not resemble any populous group of light curves get high weirdness.
Input: cached alert light curves (data/alert_lc/), non-extragalactic alerts with >= 20 G epochs.
Output: results/weirdness.csv. Usage: python src/weirdness.py
"""
import numpy as np
import pandas as pd
from scipy import sparse, stats
from sklearn.ensemble import RandomForestClassifier

import alert_lc
from alert_census import event_features, extragalactic
from tap import DATA, RESULTS, save_csv

SEED = 20261207
CONTROLS = ["Gaia17bpp", "Gaia19dpn", "Gaia20emj", "Gaia20dhm", "Gaia23btd", "Gaia19bis", "Gaia17akq"]


def lc_features(lc):
    """Shape features of one G light curve (magnitudes; larger = fainter)."""
    d = lc.sort_values("g_obs_time")
    t, g = d.g_obs_time.to_numpy(float), d.g_mag.to_numpy(float)
    f = {k: v for k, v in event_features(d, np.random.default_rng(0)).items()
         if k in ("n_g", "depth", "asym_m", "frac_faint", "faint_span_d", "n_episodes")}
    med = np.median(g)
    sd = 1.4826 * np.median(np.abs(g - med))
    p5, p95 = np.percentile(g, [5, 95])
    dg, dt = np.diff(g), np.diff(t)
    nightly = dt > 0.5  # Gaia epochs within one visit are hours apart; slopes between visits only
    slope = np.abs(dg[nightly] / dt[nightly]) if nightly.any() else np.array([0.0])
    base = np.quantile(g, 0.2)
    faint = g > base + 0.5
    run, best, start = 0.0, 0.0, None  # longest stretch of consecutive faint epochs, in days
    for ti, fi in zip(t, faint):
        if fi:
            start = ti if start is None else start
            best = max(best, ti - start)
        else:
            start = None
    f.update(amp_5_95=p95 - p5, robust_sd=sd, skew=float(stats.skew(g)), kurt=float(stats.kurtosis(g)),
             eta=float(np.sum(dg ** 2) / (len(g) - 1) / np.var(g)) if np.var(g) > 0 else 2.0,
             beyond_1sd=float(np.mean(np.abs(g - g.mean()) > g.std())),
             max_slope=float(np.max(slope)), med_slope=float(np.median(slope)),
             longest_faint_d=best, span_d=float(t.max() - t.min()))
    return f


def weirdness(X, n_trees=500, seed=SEED):
    rng = np.random.default_rng(seed)
    synth = np.column_stack([rng.choice(X[:, j], len(X)) for j in range(X.shape[1])])
    rf = RandomForestClassifier(n_estimators=n_trees, random_state=seed, n_jobs=-1, min_samples_leaf=1)
    rf.fit(np.vstack([X, synth]), np.r_[np.ones(len(X)), np.zeros(len(X))])
    leaves = rf.apply(X)  # (n, n_trees) leaf index per tree
    # One-hot leaf matrix L (n x total leaves); L L^T counts the trees in which two objects share a leaf.
    offs = np.cumsum([0] + [e.tree_.node_count for e in rf.estimators_[:-1]])
    cols = (leaves + offs).ravel()
    rows = np.repeat(np.arange(len(X)), n_trees)
    L = sparse.csr_matrix((np.ones(len(cols), np.float32), (rows, cols)))
    S = (L @ L.T).toarray() / n_trees
    np.fill_diagonal(S, np.nan)
    return 1 - np.nanmean(S, axis=1), rf


def main():
    a = pd.read_csv(DATA / "gaia_alerts_index.csv")
    a = a[~extragalactic(a.Comment) & ~extragalactic(a.Class)]
    a = a[[(alert_lc.ADIR / f"{n}.csv").exists() for n in a.Name]]
    alert_lc.OFFLINE = True
    rows = []
    for n in a.Name:
        lc = alert_lc.fetch(n)
        if len(lc) >= 20:
            rows.append({"Name": n, **lc_features(lc)})
    d = pd.DataFrame(rows).replace([np.inf, -np.inf], np.nan)
    feats = [c for c in d.columns if c != "Name"]
    d[feats] = d[feats].fillna(d[feats].median())
    print(f"light curves with >= 20 epochs: {len(d)}; features: {len(feats)}", flush=True)
    w, rf = weirdness(d[feats].to_numpy(float))
    d["weirdness"] = w
    d["pct"] = d.weirdness.rank(pct=True) * 100
    d = d.merge(a[["Name", "Comment", "Class"]], on="Name", how="left").sort_values("weirdness", ascending=False)
    save_csv(d, RESULTS / "weirdness.csv")
    imp = pd.Series(rf.feature_importances_, feats).sort_values(ascending=False)
    print("feature importances (real vs synthetic):", imp.round(3).to_dict())
    c = d[d.Name.isin(CONTROLS)][["Name", "pct", "weirdness"]]
    print(c.round(2).to_string(index=False))
    print(f"W1: median control percentile {c.pct.median():.1f} (pass >= 80): {'PASS' if c.pct.median() >= 80 else 'FAIL'}")
    rho = stats.spearmanr(d.weirdness, d.n_g).statistic
    print(f"W2: Spearman rho(weirdness, n_g) = {rho:.2f} (pass |rho| <= 0.3): {'PASS' if abs(rho) <= 0.3 else 'FAIL'}")
    with pd.option_context("display.width", 250, "display.max_colwidth", 70):
        print(d.head(30)[["Name", "pct", "n_g", "depth", "asym_m", "amp_5_95", "longest_faint_d", "Comment"]].round(2).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
