# Statistics

Statistical methods used in this portfolio, with where each one is applied. Drug-addiction results come from the original survey data; healthcare results come from a synthetic dataset and are for practice only.

## Methods applied
| Method | Used for | Where |
|---|---|---|
| Chi-square test of independence | Association between categorical variables and an outcome | [Drug Addiction project](../Projects/drug-addiction-bangladesh/outputs/statistical_analysis/statistical_analysis_report.md), [Healthcare findings](../Projects/healthcare-dashboard/outputs/findings.md) |
| Cramér's V | Effect size for chi-square tests | Same reports |
| Continuity (Yates) correction | 2 x 2 tables, as reported by SPSS | Drug Addiction report |
| Welch t-test and Mann-Whitney U | Comparing two groups on a numeric measure | Healthcare findings |
| Holm correction | Controlling error across many tests | [Drug Addiction report](../Projects/drug-addiction-bangladesh/outputs/statistical_analysis/statistical_analysis_report.md) |
| Kruskal-Wallis test | Comparing skewed costs across departments | [Healthcare findings](../Projects/healthcare-dashboard/outputs/findings.md) |
| Spearman correlation | Monotonic association (stay vs cost, stay vs satisfaction) | Healthcare findings |
| Logistic regression | Predicting a binary outcome, with holdout accuracy, majority-class baseline and ROC-AUC | Drug Addiction report |

## Practice notes
- Report effect sizes with p-values; a small p-value alone does not mean an important effect.
- Check expected counts before trusting a chi-square test.
- Association is not causation.

## Not yet covered
ANOVA, OLS regression, and factor analysis appear in the original thesis notes but have not been reproduced here.
