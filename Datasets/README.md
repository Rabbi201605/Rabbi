# Datasets

This folder is intended for dataset documentation and small, shareable datasets used in portfolio projects.

## Good practices
- Record the original dataset source and license.
- Explain the meaning of important variables.
- Remove personal or confidential information.
- Do not upload private, sensitive, or restricted data.
- Prefer linking to the original source when redistribution is not permitted.

A dataset description should include its title, source, number of rows and columns (when known), and the project that uses it.

## Dataset Catalog
| Dataset | Source / attribution | License | Rows x columns | Used in | Status |
|---|---|---|---|---|---|
| [Drug addiction in Bangladesh – Reasons](../Projects/drug-addiction-bangladesh/data/original/) | Mostafa Mohiuddin Jalal Protik (Kaggle) | To be verified on Kaggle | 1,426 x 26 (verified after loading) | [Drug Addiction in Bangladesh](../Projects/drug-addiction-bangladesh/) | Original recovered and committed; checksum in `SHA256SUMS`; real survey data |
| [Synthetic healthcare admissions](synthetic-healthcare/) | Simulated (seed 42) | Own work, simulated | 2,010 x 13 | [Healthcare Dashboard](../Projects/healthcare-dashboard/) | Committed; not real data |

Update this table whenever a dataset is added, and confirm its license before sharing any copy.

## Template for a New Dataset Entry
```
### <Dataset title>
- Source URL:
- Author / publisher:
- License / terms of use:
- Date accessed:
- Rows x columns:
- Unit of observation:
- Key variables and their meaning:
- Known limitations:
- Used in project:
```
