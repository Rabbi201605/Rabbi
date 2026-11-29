"""ANOVA, t-tests, correlation, OLS, multicollinearity, binary logistic regression and
exploratory factor analysis for the ORIGINAL "Drug addiction in Bangladesh" survey data.

All survey columns are text labels, so the methods below need a numeric coding. The coding
used here is chosen by this script (see CODING and docs/coding_scheme.md); the earlier
thesis coding is not recorded in the dataset, so results can differ from the thesis tables.

Run from the project folder:
    python src/advanced_analysis.py
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from sklearn.decomposition import FactorAnalysis
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.oneway import anova_oneway
from statsmodels.stats.outliers_influence import variance_inflation_factor

from statistical_analysis import Y, holm, load

# --- Numeric coding (higher = more of the thing named by the column) ------------------
# Labels not listed (for example "Not sure", "Not reported", "I have no idea") become missing.
CODING: dict[str, dict[str, float]] = {
    "Age": {"10 to 14 years": 1, "15 to 22 years": 2, "between 22 to 35 years": 3,
            "between 35 to 48": 4, "above 48": 5},
    "Education": {"Primary Education": 1, "S.S.C /O levels": 2, "H.S.C / A levels": 3,
                  "Undergraduate": 4, "Graduate/Degree": 5, "Postgraduate (MSc/PhD)": 6},
    "Family relationship": {"Communication gap": 0, "Average": 1, "Satisfactory": 2},
    "Financials of family": {"Poor / weak": 1, "Medium": 2, "Solvent": 3, "Rich / Strong": 4},
    "Smoking": {"No, I don't": 0, "Yes, occasionally": 1, "Yes, every day.": 2},
    "friends’ houses at night": {"No, I don't": 0, "Sometimes": 1, "Yes, often I do.": 2},
    "If chance given to taste drugs": {"no, i'll not": 0, "i don't know/ confused": 1, "I'll try": 2},
    "Frequency of drug usage": {"Never/ Not applicable": 0, "Occasionally": 1,
                                "Once/twice a week": 2, "Regularly": 3},
    "no. of friends": {"Few (1-4)": 0, "Many (more than 5)": 1},
    "Gender": {"Female": 0, "Male": 1},
}
YES_NO = ["Conflict with law", "Failure in life", "Suicidal thoughts", "Addicted person in family",
          "Living with drug user", "Friends influence", "Satisfied with workplace",
          "Case in court", "Withdrawal symptoms", Y]
for _c in YES_NO:
    CODING[_c] = {"No": 0, "Yes": 1}
CODING["Friends influence"] = {"No, they don't": 0, "Yes, often they do": 1}
CODING["Easy to control use of drug"] = {"No, It's not possible": 0, "Yes, It's possible": 1}

SHORT = {
    "Age": "age_band", "Education": "education", "Family relationship": "family_relationship",
    "Financials of family": "family_finances", "Smoking": "smoking",
    "friends’ houses at night": "friends_houses_night", "If chance given to taste drugs": "would_try",
    "Frequency of drug usage": "use_frequency", "no. of friends": "many_friends", "Gender": "male",
    "Conflict with law": "conflict_law", "Failure in life": "failure_in_life",
    "Suicidal thoughts": "suicidal_thoughts", "Addicted person in family": "addicted_in_family",
    "Living with drug user": "lives_with_user", "Friends influence": "friends_influence",
    "Satisfied with workplace": "satisfied_workplace", "Case in court": "case_in_court",
    "Withdrawal symptoms": "withdrawal", Y: "ever_taken_drug",
    "Easy to control use of drug": "control_possible",
}

# Predictors for the regression models (drug-use descriptors are left out).
# "Case in court" is almost the same answer as "Conflict with law" (VIF above 9 when both are
# in the model, which makes their coefficients unstable), so the regression models keep
# "Conflict with law" and drop "Case in court". The full-set VIFs are saved in vif_full_set.csv.
COLLINEAR = "case_in_court"
PREDICTORS = ["age_band", "education", "family_relationship", "family_finances", "smoking",
              "friends_houses_night", "would_try", "male", "conflict_law", "failure_in_life",
              "suicidal_thoughts", "addicted_in_family", "lives_with_user", "friends_influence",
              "satisfied_workplace"]
FA_ITEMS = PREDICTORS + [COLLINEAR, "many_friends"]
ANOVA_GROUPS = ["Smoking", "Education", "Family relationship", "Financials of family", "Age",
                "Live with", "Spend most time", "friends’ houses at night"]
TTEST_VARS = ["Gender", "Conflict with law", "Failure in life", "Suicidal thoughts",
              "Addicted person in family", "Living with drug user", "Friends influence",
              "Satisfied with workplace", "Case in court"]
DV = "use_frequency"


def encode(df: pd.DataFrame) -> pd.DataFrame:
    num = pd.DataFrame(index=df.index)
    for col, mapping in CODING.items():
        num[SHORT[col]] = df[col].map(mapping)
    return num


def eta_squared(groups: list[np.ndarray]) -> float:
    allv = np.concatenate(groups)
    ss_b = sum(len(g) * (g.mean() - allv.mean()) ** 2 for g in groups)
    ss_t = ((allv - allv.mean()) ** 2).sum()
    return float(ss_b / ss_t)


def kmo(corr: np.ndarray) -> tuple[float, np.ndarray]:
    inv = np.linalg.pinv(corr)
    d = np.sqrt(np.outer(np.diag(inv), np.diag(inv)))
    partial = -inv / d
    np.fill_diagonal(partial, 0)
    r = corr.copy()
    np.fill_diagonal(r, 0)
    r2, p2 = r ** 2, partial ** 2
    return float(r2.sum() / (r2.sum() + p2.sum())), r2.sum(0) / (r2.sum(0) + p2.sum(0))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--input", default="data/original/Drug_Addiction_in_Bangladesh.csv")
    ap.add_argument("--output", default="outputs/advanced_analysis")
    a = ap.parse_args()
    out = Path(a.output)
    out.mkdir(parents=True, exist_ok=True)
    _, df = load(Path(a.input), "yes")
    num = encode(df)
    pd.DataFrame([{"column": c, "short_name": SHORT[c], "coding": "; ".join(f"{k} = {v:g}" for k, v in m.items())}
                  for c, m in CODING.items()]).to_csv(out / "numeric_coding.csv", index=False)

    # ---- One-way ANOVA of use frequency (0-3) across groups -----------------------------
    rows = []
    for col in ANOVA_GROUPS:
        d = pd.DataFrame({"g": df[col], "y": num[DV]}).dropna()
        groups = [g["y"].to_numpy() for _, g in d.groupby("g") if len(g) >= 5]
        f, p = stats.f_oneway(*groups)
        welch = anova_oneway(groups, use_var="unequal", welch_correction=True)
        h, kp = stats.kruskal(*groups)
        lev_p = stats.levene(*groups).pvalue
        rows.append({"grouping_variable": col, "groups": len(groups), "n": int(sum(map(len, groups))),
                     "F": f, "p_anova": p, "eta_squared": eta_squared(groups),
                     "welch_F": float(welch.statistic), "p_welch": float(welch.pvalue),
                     "kruskal_H": h, "p_kruskal": kp, "levene_p": lev_p})
    anova = pd.DataFrame(rows)
    anova["p_anova_holm"] = holm(anova["p_anova"].to_numpy())
    anova.sort_values("F", ascending=False).to_csv(out / "anova_use_frequency.csv", index=False)

    # Tukey HSD for the strongest grouping variable
    top = anova.sort_values("F", ascending=False).iloc[0]["grouping_variable"]
    d = pd.DataFrame({"g": df[top], "y": num[DV]}).dropna()
    tuk = stats.tukey_hsd(*[g["y"].to_numpy() for _, g in d.groupby("g")])
    labels = [k for k, _ in d.groupby("g")]
    tk = []
    for i in range(len(labels)):
        for j in range(i + 1, len(labels)):
            ci = tuk.confidence_interval()
            tk.append({"group_a": labels[i], "group_b": labels[j],
                       "mean_diff": float(d[d.g == labels[i]].y.mean() - d[d.g == labels[j]].y.mean()),
                       "p_tukey": float(tuk.pvalue[i, j]),
                       "ci_low": float(ci.low[i, j]), "ci_high": float(ci.high[i, j])})
    pd.DataFrame(tk).to_csv(out / f"tukey_{SHORT.get(top, top.replace(' ', '_'))}.csv", index=False)

    # ---- Welch t-tests (two groups) ------------------------------------------------------
    rows = []
    for col in TTEST_VARS:
        d = pd.DataFrame({"g": df[col], "y": num[DV]}).dropna()
        d = d[d["g"].isin(["Yes", "No", "Male", "Female", "Yes, often they do", "No, they don't"])]
        names = sorted(d["g"].unique())
        x0, x1 = (d.loc[d.g == n, "y"].to_numpy() for n in names)
        t = stats.ttest_ind(x1, x0, equal_var=False)
        sp = np.sqrt(((len(x0) - 1) * x0.var(ddof=1) + (len(x1) - 1) * x1.var(ddof=1)) / (len(x0) + len(x1) - 2))
        rows.append({"variable": col, "group_0": names[0], "group_1": names[1], "n0": len(x0), "n1": len(x1),
                     "mean_0": x0.mean(), "mean_1": x1.mean(), "welch_t": t.statistic, "p_welch": t.pvalue,
                     "cohens_d": (x1.mean() - x0.mean()) / sp,
                     "p_mann_whitney": stats.mannwhitneyu(x1, x0, alternative="two-sided").pvalue})
    tt = pd.DataFrame(rows)
    tt["p_welch_holm"] = holm(tt["p_welch"].to_numpy())
    tt.to_csv(out / "ttests_use_frequency.csv", index=False)

    # ---- Spearman correlations -----------------------------------------------------------
    cols = [c for c in num.columns if c != "control_possible"]
    corr = num[cols].corr(method="spearman")
    corr.round(3).to_csv(out / "spearman_correlation_matrix.csv")
    fig, ax = plt.subplots(figsize=(9, 8))
    im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(cols)), cols, rotation=90, fontsize=7)
    ax.set_yticks(range(len(cols)), cols, fontsize=7)
    fig.colorbar(im, ax=ax, shrink=0.8)
    ax.set_title("Spearman correlations of coded variables")
    fig.tight_layout()
    fig.savefig(out / "correlation_heatmap.png", dpi=160)
    plt.close(fig)

    # ---- OLS: use frequency (0-3) on predictors, robust (HC3) SE -------------------------
    md = num[PREDICTORS + [DV]].dropna()
    X = sm.add_constant(md[PREDICTORS])
    ols = sm.OLS(md[DV], X).fit(cov_type="HC3")
    ci = ols.conf_int()
    pd.DataFrame({"term": ols.params.index, "coef": ols.params.values, "robust_se": ols.bse.values,
                  "t": ols.tvalues.values, "p": ols.pvalues.values,
                  "ci_low": ci[0].values, "ci_high": ci[1].values}).to_csv(out / "ols_coefficients.csv", index=False)
    classic = sm.OLS(md[DV], X).fit()
    bp = het_breuschpagan(classic.resid, X)
    ols_stats = {"n": int(len(md)), "r2": classic.rsquared, "adj_r2": classic.rsquared_adj,
                 "f": classic.fvalue, "f_p": classic.f_pvalue, "bp_lm_p": bp[1],
                 "durbin_watson": sm.stats.durbin_watson(classic.resid)}
    pd.DataFrame([ols_stats]).to_csv(out / "ols_model_summary.csv", index=False)
    vif = pd.DataFrame({"variable": PREDICTORS,
                        "vif": [variance_inflation_factor(X.values, i + 1) for i in range(len(PREDICTORS))]})
    vif.sort_values("vif", ascending=False).to_csv(out / "vif.csv", index=False)
    full = PREDICTORS + [COLLINEAR]
    fd = num[full].dropna()
    fx = sm.add_constant(fd)
    vif_full = pd.DataFrame({"variable": full,
                             "vif": [variance_inflation_factor(fx.values, i + 1) for i in range(len(full))]})
    vif_full.sort_values("vif", ascending=False).to_csv(out / "vif_full_set.csv", index=False)
    pair_r = float(num[["conflict_law", COLLINEAR]].corr().iloc[0, 1])

    # ---- Binary logistic regression: ever taken drug ------------------------------------
    ld = num[PREDICTORS + ["ever_taken_drug"]].dropna()
    lx = sm.add_constant(ld[PREDICTORS])
    logit = sm.Logit(ld["ever_taken_drug"], lx).fit(disp=0, maxiter=200)
    lci = logit.conf_int()
    lo = pd.DataFrame({"term": logit.params.index, "odds_ratio": np.exp(logit.params.values),
                       "or_ci_low": np.exp(lci[0].values), "or_ci_high": np.exp(lci[1].values),
                       "p": logit.pvalues.values})
    lo.to_csv(out / "logistic_odds_ratios.csv", index=False)
    pd.DataFrame([{"n": int(logit.nobs), "pseudo_r2_mcfadden": logit.prsquared, "llr_p": logit.llr_pvalue,
                   "aic": logit.aic}]).to_csv(out / "logistic_model_summary.csv", index=False)

    # ---- Exploratory factor analysis ----------------------------------------------------
    fa = num[FA_ITEMS].dropna()
    z = (fa - fa.mean()) / fa.std(ddof=0)
    r = np.corrcoef(z.to_numpy(), rowvar=False)
    n, p = z.shape
    chi2 = -(n - 1 - (2 * p + 5) / 6) * np.log(np.linalg.det(r))
    df_b = p * (p - 1) / 2
    bart_p = float(stats.chi2.sf(chi2, df_b))
    kmo_all, kmo_each = kmo(r)
    eig = np.sort(np.linalg.eigvalsh(r))[::-1]
    k = int((eig > 1).sum())
    fa_model = FactorAnalysis(n_components=k, rotation="varimax", random_state=2026).fit(z)
    load_df = pd.DataFrame(fa_model.components_.T, index=FA_ITEMS, columns=[f"Factor{i + 1}" for i in range(k)])
    load_df["kmo_item"] = kmo_each
    load_df.round(3).to_csv(out / "factor_loadings_varimax.csv")
    ev = np.sum(fa_model.components_ ** 2, axis=1)
    pd.DataFrame({"factor": [f"Factor{i + 1}" for i in range(k)], "ss_loadings": ev,
                  "pct_variance": ev / p * 100}).to_csv(out / "factor_variance.csv", index=False)
    pd.DataFrame({"component": range(1, p + 1), "eigenvalue": eig}).to_csv(out / "factor_eigenvalues.csv", index=False)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(range(1, p + 1), eig, "o-")
    ax.axhline(1, color="grey", ls="--", lw=1)
    ax.set(title="Scree plot (Kaiser criterion: eigenvalue > 1)", xlabel="Component", ylabel="Eigenvalue")
    fig.tight_layout()
    fig.savefig(out / "scree_plot.png", dpi=160)
    plt.close(fig)

    # ---- Report -------------------------------------------------------------------------
    a_sorted = anova.sort_values("F", ascending=False)
    coef = pd.read_csv(out / "ols_coefficients.csv").query("term != 'const'")
    coef = coef.reindex(coef["t"].abs().sort_values(ascending=False).index)
    lo2 = lo[lo.term != "const"].copy()
    lo2 = lo2.reindex((np.log(lo2.odds_ratio)).abs().sort_values(ascending=False).index)
    L = [
        "# Advanced Statistical Analysis: Drug Addiction in Bangladesh (original data)", "",
        "Generated by `python src/advanced_analysis.py`. Survey answers are text labels, so every method "
        "below uses the numeric coding in `numeric_coding.csv` (ordered categories scored 0, 1, 2, ...; "
        "'Not sure' and similar answers treated as missing). **This coding is my own choice, not the "
        "thesis coding, so numbers can differ from the thesis tables.** Use-frequency score: "
        "Never = 0, Occasionally = 1, Once/twice a week = 2, Regularly = 3.", "",
        "## 1. One-way ANOVA: use-frequency score by group", "",
        "| Grouping variable | n | F | p (ANOVA) | Holm p | eta² | Welch p | Kruskal-Wallis p |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r_ in a_sorted.iterrows():
        L.append(f"| {r_.grouping_variable} | {int(r_.n)} | {r_.F:.2f} | {r_.p_anova:.3g} | {r_.p_anova_holm:.3g} | "
                 f"{r_.eta_squared:.3f} | {r_.p_welch:.3g} | {r_.p_kruskal:.3g} |")
    L += ["", f"Largest effect: **{top}** (eta² = {a_sorted.iloc[0].eta_squared:.3f}); pairwise Tukey HSD in "
          "`tukey_*.csv`. The score is a 4-level ordinal measure with unequal group sizes and unequal "
          "variances in some groups (`levene_p` in the CSV), so the Welch and Kruskal-Wallis columns are "
          "the safer check.", "",
          "## 2. Welch t-tests: use-frequency score between two groups", "",
          "| Variable (compared vs reference) | Mean, reference | Mean, compared | Welch p | Holm p | Cohen's d |", "|---|---:|---:|---:|---:|---:|"]
    for _, r_ in tt.sort_values("p_welch").iterrows():
        L.append(f"| {r_.variable} ({r_.group_1} vs {r_.group_0}) | {r_.mean_0:.2f} | {r_.mean_1:.2f} | "
                 f"{r_.p_welch:.3g} | {r_.p_welch_holm:.3g} | {r_.cohens_d:.2f} |")
    L += ["", "Cohen's d is positive when the compared group has the higher use-frequency score. "
          "These are unadjusted comparisons; the regression below adjusts for the other variables.", "",
          "## 3. OLS regression: use-frequency score", "",
          f"- n = {ols_stats['n']:,} complete cases; R² = {ols_stats['r2']:.3f}, adjusted R² = {ols_stats['adj_r2']:.3f}; "
          f"F-test p = {ols_stats['f_p']:.3g}",
          f"- Breusch-Pagan heteroscedasticity p = {ols_stats['bp_lm_p']:.3g}; coefficients below use HC3 robust standard errors",
          f"- Multicollinearity: 'Case in court' and 'Conflict with law' are almost the same answer (correlation "
          f"{pair_r:.2f}; VIF {vif_full.set_index('variable').loc[COLLINEAR, 'vif']:.1f} when both are included), so "
          "'Case in court' is left out of the regression models. With it removed the largest VIF is "
          f"{vif['vif'].max():.2f} ({vif.sort_values('vif').iloc[-1].variable}); a VIF below 5 is the usual "
          "comfort level. Full-set VIFs are in `vif_full_set.csv`.", "",
          "| Predictor | Coefficient | Robust SE | p | 95% CI |", "|---|---:|---:|---:|---|"]
    for _, r_ in coef.iterrows():
        L.append(f"| {r_.term} | {r_.coef:+.3f} | {r_.robust_se:.3f} | {r_.p:.3g} | [{r_.ci_low:+.3f}, {r_.ci_high:+.3f}] |")
    L += ["", "The dependent variable is ordinal with only four levels, so OLS is an approximation; "
          "treat coefficients as rough size-and-direction indicators.", "",
          "## 4. Binary logistic regression: ever taken drug", "",
          f"- n = {int(logit.nobs):,}; McFadden pseudo-R² = {logit.prsquared:.3f}; likelihood-ratio p = {logit.llr_pvalue:.3g}", "",
          "| Predictor | Odds ratio | 95% CI | p |", "|---|---:|---|---:|"]
    for _, r_ in lo2.iterrows():
        L.append(f"| {r_.term} | {r_.odds_ratio:.2f} | [{r_.or_ci_low:.2f}, {r_.or_ci_high:.2f}] | {r_.p:.3g} |")
    L += ["", "Odds ratios are per one-step increase in the coded score (or Yes vs No for binary items), "
          "holding the other predictors fixed. They describe association, not cause.", "",
          "## 5. Exploratory factor analysis", "",
          f"- Items: {p} coded survey variables, n = {n:,} complete cases",
          f"- KMO = {kmo_all:.3f}; Bartlett's test chi-square = {chi2:.1f}, df = {int(df_b)}, p {'< 0.001' if bart_p < 0.001 else '= ' + format(bart_p, '.3g')}",
          f"- Factors retained by the Kaiser criterion (eigenvalue > 1): {k}; varimax rotation; "
          f"{ev.sum() / p * 100:.1f}% of total variance explained", ""]
    L += ["Loadings with |value| >= 0.40:", ""]
    for j in range(k):
        s = load_df.iloc[:, j]
        items = ", ".join(f"{i} ({v:+.2f})" for i, v in s[s.abs() >= 0.40].sort_values(key=abs, ascending=False).items())
        L.append(f"- **Factor {j + 1}** ({ev[j] / p * 100:.1f}% of variance): {items or 'no loading >= 0.40'}")
    L += ["", "KMO below about 0.60 means the items share little common variance and a factor solution "
          "is weak. Pearson correlations on ordinal and binary items are an approximation (polychoric "
          "correlations would be better); treat the factors as exploratory, not as validated scales.", "",
          "## Limitations",
          "- The numeric coding is an assumption; a different, equally defensible coding can change results.",
          "- The sample is not a general-population sample (75% report having taken drugs); use-frequency "
          "scores include never-users as zero.",
          "- Cross-sectional self-report data cannot show cause and effect.",
          "- Regression and factor analysis drop respondents with missing or 'Not sure' answers; "
          "n is reported with each model.", ""]
    (out / "advanced_analysis_report.md").write_text("\n".join(L), encoding="utf-8")
    print(f"Done. Outputs in {out}.")


if __name__ == "__main__":
    main()
