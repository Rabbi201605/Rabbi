# Drug Addiction in Bangladesh: A Statistical Analysis

## Project Overview
This project examines social, family and behavioural factors associated with reporting that a respondent has ever taken drugs. It is based on the secondary survey dataset **"Drug addiction in Bangladesh – Reasons"** by Mostafa Mohiuddin Jalal Protik (Kaggle), which was also the data of my earlier Statistics thesis.

- **Data:** 1,426 respondents, 26 variables, all stored as text labels (age is in bands)
- **Outcome:** `Ever taken drug` (Yes / No)
- **Source:** https://www.kaggle.com/protikmostafa/drug-addiction-in-bangladesh-reasons

The original file has been recovered, checked against the thesis, and is committed in `data/original/` (SHA-256 in `data/original/SHA256SUMS`). **Check the dataset's license on Kaggle before redistributing or reusing it; the reuse terms have not been verified here.**

## Research Questions
1. How are demographic and educational characteristics distributed?
2. Which social, family and behavioural factors are associated with ever having taken drugs?
3. How strong are those associations (effect sizes, not only p-values)?
4. How well can the survey variables predict the outcome, and what are the limits of that model?

## Key Results
Full tables are in [`outputs/statistical_analysis/statistical_analysis_report.md`](outputs/statistical_analysis/statistical_analysis_report.md).

- 1,071 of 1,426 respondents (75.1%) answered Yes to *Ever taken drug*. This is far from a general-population rate, so the sample is not representative of Bangladesh.
- **The six chi-square values recorded in the thesis reproduce exactly** from this file (Smoking 456.520, Family relationship 247.952, Withdrawal symptoms 92.594, Education 59.400, Living with drug user 32.001, Gender 22.719). See `outputs/statistical_analysis/thesis_reproduction_check.csv`.
- Strongest associations with the outcome (Cramér's V): Smoking 0.57, Family relationship 0.42 (misspelt labels merged), then drug-related descriptors such as *Enjoyable with-* and *Withdrawal symptoms*.
- 16 of 24 tested variables remain significant after Holm correction; effect sizes are mostly small to moderate.
- A logistic regression on 21 survey variables reaches 86.6% holdout accuracy (majority-class baseline 75.1%), ROC-AUC 0.906. This is a predictive association, not a causal model.

### Advanced analysis (ANOVA, t-tests, OLS, logistic regression, factor analysis)
Full report: [`outputs/advanced_analysis/advanced_analysis_report.md`](outputs/advanced_analysis/advanced_analysis_report.md). These methods need numbers, so ordered answers are scored (for example smoking: No = 0, occasionally = 1, every day = 2; see `outputs/advanced_analysis/numeric_coding.csv`). **The coding is my own choice, not the thesis coding, so these numbers can differ from the thesis tables.**

- **ANOVA** on a 0–3 use-frequency score: smoking explains the most variance (eta² = 0.34), then family relationship (0.17), then education (0.05). Age and visiting friends' houses at night are not significant.
- **OLS** (R² = 0.44, robust standard errors): smoking (+0.76 per step) and family relationship (−0.36 per step) have the largest effects among the clear predictors. 'Case in court' was dropped from the regressions because it is almost the same answer as 'Conflict with law' (correlation 0.93, VIF 9.4).
- **Logistic regression** for *Ever taken drug* (McFadden R² = 0.34): smoking (odds ratio 4.9 per step) and a poor family relationship are the strongest predictors.
- **Factor analysis**: KMO = 0.56 is below the usual 0.60 threshold, so there is little shared structure; the one clear factor is just the court/law pair. Treat it as exploratory only.

Charts: [outcome distribution](outputs/statistical_analysis/outcome_distribution.png) · [effect sizes](outputs/statistical_analysis/categorical_effect_sizes.png)

## Repository Contents
- `data/original/`: the recovered original CSV (unchanged) and its checksum
- `data/raw/`, `data/processed/`: git-ignored folders for local copies and derived files
- `docs/codebook.md`: every column, its categories and counts, and all cleaning decisions
- `src/statistical_analysis.py`: full reproducible analysis (data checks, frequency tables, chi-square, Cramér's V, Holm correction, thesis reproduction check, logistic regression, report)
- `src/advanced_analysis.py`: ANOVA (with Welch and Kruskal-Wallis checks, Tukey HSD), Welch t-tests, Spearman correlations, OLS with robust errors and VIF, binary logistic regression, factor analysis (KMO, Bartlett, varimax)
- `outputs/advanced_analysis/`: tables, charts (correlation heatmap, scree plot) and the Markdown report for the above
- `src/eda.py`: generic EDA for any CSV (missing values, frequency tables)
- `src/association_tests.py`: chi-square and Cramér's V for any CSV and outcome column
- `outputs/statistical_analysis/`: generated tables, charts and the Markdown report

## How to Run
```bash
python -m pip install -r requirements.txt
python src/statistical_analysis.py
python src/advanced_analysis.py
```
Use `--missing-outcome drop` to drop the one respondent with a blank outcome instead of counting them as "Yes" (the thesis coding). A GitHub Actions workflow runs the same script on every push and uploads the outputs as an artifact.

## Data Cleaning Decisions
The raw file is never edited. In the analysis copy:
- Two misspelt labels of *Family relationship* ("Communicaiton gap", "Communcaiton gap") are merged into "Communication gap".
- Blanks in *Mental/emotional problem*, *no. of friends* and *Addicted person in family* are labelled "Not reported".
- One blank *Ever taken drug* value is counted as "Yes", matching the thesis analysis.
- 20 exact duplicate rows are kept (no respondent ID; identical categorical answers can be genuine).

## Limitations and Ethics
- The sampling design is not documented, and the high share of Yes answers shows the sample is not a general population sample.
- Association does not establish causation; many variables describe the respondent's current situation.
- Answers are self-reported and several questions are sensitive.
- The advanced analysis depends on the numeric coding I chose; ordered labels scored 0, 1, 2 assume equal spacing between categories.
- Some variables combine several answers into one label, which makes their chi-square tests sparse.
- The data contain no names or identifiers, but they describe sensitive behaviour; report results at group level only.

## Earlier Thesis Methods
The thesis methods (chi-square, ANOVA, t-tests, correlation, OLS, binary logistic regression, multicollinearity checks and factor analysis) are all implemented now. Only the chi-square values could be checked against recorded thesis numbers; the thesis numeric coding was not available, so the other results are new calculations on a documented coding, not reproductions.
