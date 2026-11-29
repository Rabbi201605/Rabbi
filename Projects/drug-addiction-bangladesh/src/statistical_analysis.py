"""Statistical analysis of the ORIGINAL survey dataset "Drug addiction in Bangladesh - Reasons".

Source: Mostafa Mohiuddin Jalal Protik (Kaggle). 1,426 respondents x 26 variables.
Every column is a text label (no numeric codes), so no code book is needed to read the
tables, but see docs/codebook.md for the categories and the cleaning decisions.

Run from the project folder:
    python src/statistical_analysis.py
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

N_ROWS, N_COLS = 1426, 26
Y = "Ever taken drug"

# Columns that describe drug use itself. They are consequences or features of the outcome,
# so they are reported but excluded from the predictive model.
POST_OUTCOME = {
    "Frequency of drug usage", "Withdrawal symptoms",
    "Easy to control use of drug", "Enjoyable with-",
}
# Frequency of use is a direct restatement of the outcome (Never = No), so it is not tested.
NOT_TESTED = {"Frequency of drug usage"}
# Columns whose blanks mean "not answered / not applicable" rather than random loss.
FILL_NOT_REPORTED = ["Mental/emotional problem", "no. of friends", "Addicted person in family"]

# Misspellings found in the raw file ("Communicaiton gap", "Communcaiton gap").
RECODE = {"Family relationship": {"Communicaiton gap": "Communication gap",
                                  "Communcaiton gap": "Communication gap"}}

# Chi-square values recorded in the earlier thesis analysis (SPSS notes).
HISTORICAL = {
    "Smoking": 456.520, "Family relationship": 247.952, "Withdrawal symptoms": 92.594,
    "Education": 59.400, "Living with drug user": 32.001, "Gender": 22.719,
}


def cramers_v(tab: pd.DataFrame) -> float:
    chi2 = chi2_contingency(tab, correction=False)[0]
    n = tab.to_numpy().sum()
    den = n * (min(tab.shape) - 1)
    return float(np.sqrt(chi2 / den)) if den > 0 else float("nan")


def pearson(tab: pd.DataFrame, yates: bool) -> tuple[float, int, float, np.ndarray]:
    chi2, p, dof, expected = chi2_contingency(tab, correction=yates)
    return float(chi2), int(dof), float(p), expected


def holm(p: np.ndarray) -> np.ndarray:
    order = np.argsort(p)
    adj = np.maximum.accumulate(np.minimum(1, p[order] * (len(p) - np.arange(len(p)))))
    out = np.empty_like(adj)
    out[order] = adj
    return out


def load(path: Path, missing_outcome: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    raw = pd.read_csv(path)
    if raw.shape != (N_ROWS, N_COLS):
        raise ValueError(f"Expected {N_ROWS} x {N_COLS}; got {raw.shape}")
    if Y not in raw.columns:
        raise ValueError(f"Missing outcome column: {Y}")
    df = raw.copy()
    for col, mapping in RECODE.items():
        df[col] = df[col].replace(mapping)
    for col in FILL_NOT_REPORTED:
        df[col] = df[col].fillna("Not reported")
    if missing_outcome == "yes":
        # One respondent has a blank outcome but reports withdrawal symptoms and a wish to
        # try drugs. The earlier thesis analysis counted this row as "Yes"; doing the same
        # reproduces its published statistics exactly (see the reproduction table).
        df[Y] = df[Y].fillna("Yes")
    elif missing_outcome == "drop":
        df = df.dropna(subset=[Y])
    return raw, df


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--input", default="data/original/Drug_Addiction_in_Bangladesh.csv")
    ap.add_argument("--output", default="outputs/statistical_analysis")
    ap.add_argument("--missing-outcome", choices=["yes", "drop"], default="yes",
                    help="How to treat the single blank 'Ever taken drug' value (default: yes).")
    a = ap.parse_args()
    src, out = Path(a.input), Path(a.output)
    if not src.exists():
        raise FileNotFoundError(f"Missing dataset: {src}")
    out.mkdir(parents=True, exist_ok=True)
    raw, df = load(src, a.missing_outcome)

    # ---- Data quality -------------------------------------------------------------
    quality = pd.DataFrame({
        "column": raw.columns, "missing_n": raw.isna().sum().values,
        "missing_pct": (raw.isna().mean().values * 100).round(2),
        "unique_values": raw.nunique().values,
    })
    quality.to_csv(out / "data_quality.csv", index=False)
    n_dup = int(raw.duplicated().sum())

    freq = []
    for col in raw.columns:
        vc = df[col].value_counts(dropna=False)
        for value, n in vc.items():
            freq.append({"variable": col, "value": value, "n": int(n),
                         "percent": round(n / len(df) * 100, 2)})
    pd.DataFrame(freq).to_csv(out / "frequency_tables.csv", index=False)

    counts = df[Y].value_counts().rename_axis("ever_taken_drug").reset_index(name="n")
    counts["percent"] = (counts["n"] / len(df) * 100).round(2)
    counts.to_csv(out / "outcome_distribution.csv", index=False)
    n_yes = int((df[Y] == "Yes").sum())

    fig, ax = plt.subplots(figsize=(6, 4))
    order = ["No", "Yes"]
    vals = [int((df[Y] == k).sum()) for k in order]
    ax.bar(order, vals, color=["#9aa5b1", "#c0392b"])
    ax.set(title="Respondents by 'Ever taken drug'", xlabel="Ever taken drug", ylabel="Respondents")
    for i, v in enumerate(vals):
        ax.text(i, v, f"{v} ({v / len(df) * 100:.1f}%)", ha="center", va="bottom")
    fig.tight_layout()
    fig.savefig(out / "outcome_distribution.png", dpi=160)
    plt.close(fig)

    # ---- Chi-square tests for every variable vs outcome ----------------------------
    rows = []
    for col in [c for c in df.columns if c not in NOT_TESTED | {Y}]:
        tab = pd.crosstab(df[col], df[Y])
        yates = tab.shape == (2, 2)
        chi2, dof, p, exp = pearson(tab, yates)
        rows.append({
            "variable": col, "n": int(tab.to_numpy().sum()), "chi2": chi2, "df": dof,
            "p_value": p, "cramers_v": cramers_v(tab),
            "continuity_correction": yates,
            "min_expected": float(exp.min()),
            "expected_below_5_pct": float((exp < 5).mean() * 100),
        })
        tab.to_csv(out / f"crosstab_{''.join(ch if ch.isalnum() else '_' for ch in col)}.csv")
    tdf = pd.DataFrame(rows)
    tdf["p_holm"] = holm(tdf["p_value"].to_numpy())
    tdf = tdf.sort_values("chi2", ascending=False)
    tdf.to_csv(out / "categorical_association_tests.csv", index=False)

    top = tdf.head(10).sort_values("cramers_v")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(top["variable"], top["cramers_v"], color="#2c6e91")
    ax.set(title="Strongest associations with 'Ever taken drug' (Cramér's V)", xlabel="Cramér's V")
    fig.tight_layout()
    fig.savefig(out / "categorical_effect_sizes.png", dpi=160)
    plt.close(fig)

    # ---- Reproduction of the earlier thesis notes ---------------------------------
    # The thesis used the file as-is: the blank outcome counted as "Yes" and the two
    # misspelt 'Communication gap' labels left as separate categories. Reproduce it on
    # that coding, then show the effect of merging the misspellings for Family relationship.
    thesis = raw.copy()
    thesis[Y] = thesis[Y].fillna("Yes")
    repro = []
    for col, old in HISTORICAL.items():
        tab = pd.crosstab(thesis[col], thesis[Y])
        chi2, _, _, _ = pearson(tab, tab.shape == (2, 2))
        repro.append({"variable": col, "historical_chi2": old,
                      "reproduced_chi2": round(chi2, 3),
                      "difference": round(chi2 - old, 3),
                      "matches_to_3dp": bool(abs(round(chi2, 3) - old) < 0.0006),
                      "cramers_v": round(cramers_v(tab), 3)})
    repro = pd.DataFrame(repro)
    repro.to_csv(out / "thesis_reproduction_check.csv", index=False)
    fam_merged = float(tdf.loc[tdf["variable"] == "Family relationship", "chi2"].iloc[0])

    # ---- Logistic regression (holdout) --------------------------------------------
    predictors = [c for c in df.columns if c not in POST_OUTCOME | NOT_TESTED | {Y}]
    X = pd.get_dummies(df[predictors], drop_first=True, dtype=float)
    y = (df[Y] == "Yes").astype(int)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=2026, stratify=y)
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, random_state=2026))
    model.fit(Xtr, ytr)
    pred, prob = model.predict(Xte), model.predict_proba(Xte)[:, 1]
    tn, fp, fn, tp = confusion_matrix(yte, pred).ravel().tolist()
    metrics = {
        "n_total": len(X), "n_train": len(Xtr), "n_test": len(Xte),
        "accuracy": accuracy_score(yte, pred),
        "majority_class_accuracy": max(yte.mean(), 1 - yte.mean()),
        "precision": precision_score(yte, pred, zero_division=0),
        "recall": recall_score(yte, pred, zero_division=0),
        "roc_auc": roc_auc_score(yte, prob),
        "tn": tn, "fp": fp, "fn": fn, "tp": tp,
    }
    pd.DataFrame([metrics]).to_csv(out / "logistic_model_metrics.csv", index=False)
    coef = model.named_steps["logisticregression"].coef_[0]
    cdf = pd.DataFrame({"feature": X.columns, "standardized_log_odds": coef})
    cdf["odds_ratio_per_sd"] = np.exp(cdf["standardized_log_odds"])
    cdf.reindex(cdf["standardized_log_odds"].abs().sort_values(ascending=False).index).to_csv(
        out / "logistic_coefficients.csv", index=False)

    # ---- Report -------------------------------------------------------------------
    sig = tdf[tdf["p_holm"] < 0.05]["variable"].tolist()
    L = [
        "# Statistical Analysis Report: Drug Addiction in Bangladesh (original survey data)", "",
        "Data: *Drug addiction in Bangladesh - Reasons*, Mostafa Mohiuddin Jalal Protik (Kaggle). "
        "Generated by `python src/statistical_analysis.py`.", "",
        "## Data validation",
        f"- Shape: {raw.shape[0]:,} rows x {raw.shape[1]} columns (matches the source description)",
        f"- Exact duplicate rows: {n_dup} (kept; answers are categorical, so identical rows can be "
        "genuine and the file has no respondent ID)",
        f"- Missing values in raw file: {int(raw.isna().sum().sum())} cells in "
        f"{int((raw.isna().sum() > 0).sum())} columns (see `data_quality.csv`)",
        "- Misspelt labels in *Family relationship* merged: 'Communicaiton gap' and 'Communcaiton gap' "
        "-> 'Communication gap'",
        "- Blanks in *Mental/emotional problem*, *no. of friends* and *Addicted person in family* "
        "labelled 'Not reported'",
        f"- One blank *Ever taken drug* value treated as: "
        f"{'Yes (matches the thesis analysis)' if a.missing_outcome == 'yes' else 'dropped'}",
        f"- Outcome: {n_yes:,} of {len(df):,} respondents ({n_yes / len(df) * 100:.1f}%) answered Yes", "",
        "## Reproduction of the earlier thesis chi-square values", "",
        "| Variable | Thesis notes | Reproduced | Difference | Cramér's V |", "|---|---:|---:|---:|---:|",
    ]
    for _, r in repro.iterrows():
        L.append(f"| {r['variable']} | {r['historical_chi2']:.3f} | {r['reproduced_chi2']:.3f} | "
                 f"{r['difference']:+.3f} | {r['cramers_v']:.3f} |")
    L += ["", "Pearson chi-square against *Ever taken drug* on the file as the thesis used it "
          "(blank outcome counted as Yes; the misspelt labels left as separate categories). "
          "The 2 x 2 table (Gender) uses the continuity correction, as SPSS reports for 2 x 2 tables. "
          + ("All six values match the earlier notes to three decimals." if repro["matches_to_3dp"].all()
             else "Not every value matches; see `thesis_reproduction_check.csv`."),
          f"After merging the misspelt labels, Family relationship gives chi-square = {fam_merged:.3f} "
          "(df = 2), which is the value used in the ranking below.", "",
          "## Associations with 'Ever taken drug' (ranked by chi-square)", "",
          "| Variable | Chi-square | df | p-value | Cramér's V | Holm p | % expected < 5 |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for _, r in tdf.head(12).iterrows():
        L.append(f"| {r['variable']} | {r['chi2']:.3f} | {int(r['df'])} | {r['p_value']:.3g} | "
                 f"{r['cramers_v']:.3f} | {r['p_holm']:.3g} | {r['expected_below_5_pct']:.0f} |")
    L += ["", f"{len(sig)} of {len(tdf)} tested variables have Holm-adjusted p < 0.05: "
          + (", ".join(sig) if sig else "none") + ".", "",
          "## Logistic regression (holdout, 75/25 split)", "",
          f"- Predictors: {len(predictors)} survey variables (drug-use descriptors such as "
          "withdrawal symptoms and frequency excluded)",
          f"- Test accuracy: {metrics['accuracy']:.3f} (always predicting the majority class: "
          f"{metrics['majority_class_accuracy']:.3f})",
          f"- Precision: {metrics['precision']:.3f}; recall: {metrics['recall']:.3f}; "
          f"ROC-AUC: {metrics['roc_auc']:.3f}",
          f"- Confusion matrix (TN, FP, FN, TP): {tn}, {fp}, {fn}, {tp}", "",
          "## Limitations",
          "- The sampling design is not documented in the file. With about three in four respondents "
          "reporting drug use, the sample is clearly not a general-population sample, so these "
          "figures are not national prevalence estimates.",
          "- Association is not causation. Questions about the respondent's current situation "
          "(for example smoking, family relationship) cannot show what came first.",
          "- Answers are self-reported and several are sensitive (law, suicidal thoughts), so "
          "under-reporting is possible.",
          "- Some variables allow several answers combined into one label (*Motive about drug*, "
          "*Mental/emotional problem*); the combinations are sparse and their chi-square tests "
          "have many small expected counts.",
          "- A random holdout is not external validation; coefficients are predictive "
          "associations, not causal effects.",
          "- Reuse terms of the Kaggle dataset still need to be checked by the repository owner.", ""]
    (out / "statistical_analysis_report.md").write_text("\n".join(L), encoding="utf-8")
    print(f"Done: {len(df):,} rows analysed. Outputs in {out}.")


if __name__ == "__main__":
    main()
