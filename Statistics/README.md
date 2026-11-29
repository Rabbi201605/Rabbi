# Statistics

Statistical methods used in this portfolio, with where each one is applied. Drug-addiction results come from the original survey data; healthcare results come from a synthetic dataset and are for practice only.

## Methods applied
| Method | Used for | Where |
|---|---|---|
| Chi-square test of independence | Association between categorical variables and an outcome | [Drug Addiction project](../Projects/drug-addiction-bangladesh/outputs/statistical_analysis/statistical_analysis_report.md), [Healthcare findings](../Projects/healthcare-dashboard/outputs/findings.md) |
| One-way ANOVA (with Welch, Kruskal-Wallis, Tukey HSD) | Comparing a use-frequency score across groups | [Advanced analysis report](../Projects/drug-addiction-bangladesh/outputs/advanced_analysis/advanced_analysis_report.md) |
| OLS regression, robust (HC3) errors, VIF, Breusch-Pagan | Adjusted effects on use frequency; multicollinearity and heteroscedasticity checks | Advanced analysis report |
| Binary logistic regression (odds ratios) | Adjusted predictors of ever taking drugs | Advanced analysis report |
| Exploratory factor analysis (KMO, Bartlett, varimax) | Looking for shared structure among coded items | Advanced analysis report |
| Cramér's V | Effect size for chi-square tests | Same reports |
| Continuity (Yates) correction | 2 x 2 tables, as reported by SPSS | Drug Addiction report |
| Welch t-test and Mann-Whitney U | Comparing the use-frequency score between two groups (with Cohen's d) | Advanced analysis report |
| Holm correction | Controlling error across many tests | [Drug Addiction report](../Projects/drug-addiction-bangladesh/outputs/statistical_analysis/statistical_analysis_report.md) |
| Kruskal-Wallis test | Comparing skewed costs across departments | [Healthcare findings](../Projects/healthcare-dashboard/outputs/findings.md) |
| Spearman correlation | Monotonic association (stay vs cost, stay vs satisfaction) | Healthcare findings |
| Logistic regression | Predicting a binary outcome, with holdout accuracy, majority-class baseline and ROC-AUC | Drug Addiction report |

## Practice notes
- Report effect sizes with p-values; a small p-value alone does not mean an important effect.
- Check expected counts before trusting a chi-square test.
- Association is not causation.

## Not yet covered
The numeric coding used for ANOVA, OLS and factor analysis is my own; the thesis coding was not recorded, so those results are new calculations, not reproductions of the thesis tables. Polychoric correlations (better for ordinal factor analysis) are not implemented.
