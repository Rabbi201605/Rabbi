# Codebook: Drug Addiction in Bangladesh (original dataset)

Source: Mostafa Mohiuddin Jalal Protik, *Drug addiction in Bangladesh - Reasons* (Kaggle). File: `data/original/Drug_Addiction_in_Bangladesh.csv`, 1,426 rows x 26 columns, SHA-256 in `data/original/SHA256SUMS`.

Every column is stored as text labels (no numeric codes), so the labels below are exactly what the file contains. The source gives no question wording, so the column name is the only description available; do not read more into a label than it says.

Age is recorded in bands, not exact years. Columns with several selectable answers (*Motive about drug*, *Mental/emotional problem*) store the chosen answers joined by commas.

| # | Column | Categories in the file (count) | Blank |
|---|---|---|---:|
| 1 | Age | 15 to 22 years (803); between 22 to 35 years (480); between 35 to 48 (82); 10 to 14 years (60); above 48 (1) | 0 |
| 2 | Gender | Male (1080); Female (346) | 0 |
| 3 | Education | Undergraduate (786); H.S.C / A levels (276); Graduate/Degree (152); S.S.C /O levels (95); Postgraduate (MSc/PhD) (63); Primary Education (54) | 0 |
| 4 | Enjoyable with- | One drug (615); I have no idea (461); Multiple drugs (350) | 0 |
| 5 | Live with | With Family/Relatives (937); Hostel/Hall (375); Alone (114) | 0 |
| 6 | Conflict with law | No (1099); Yes (327) | 0 |
| 7 | Motive about drug | Disease, Should avoid (741); Disease (302); Social trend (175); Should avoid (168); Social trend, Should avoid (21); Disease, Social trend (11); Disease, Social trend, Should avoid (8) | 0 |
| 8 | Spend most time | Friends (510); Family/ Relatives (366); Alone (234); Job/Work place (125); Hostel (97); School (50); Business (44) | 0 |
| 9 | Failure in life | No (926); Yes (500) | 0 |
| 10 | Mental/emotional problem | 16 distinct labels, most common: Tension/Anxiety (490); Depression/ inferiority/Guilt (451); Anger (154); Depression/ inferiority/Guilt, Tension/Anxiety, Anger (21) | 234 |
| 11 | Suicidal thoughts | No (984); Yes (442) | 0 |
| 12 | Family relationship | Average (787); Satisfactory (465); Communicaiton gap (159); Communcaiton gap (15) | 0 |
| 13 | Financials of family | Medium (1004); Rich / Strong (308); Poor / weak (68); Solvent (46) | 0 |
| 14 | Addicted person in family | No (1001); Yes (401); Not sure (22) | 2 |
| 15 | no. of friends | Few (1-4) (870); Many (more than 5) (433) | 123 |
| 16 | Withdrawal symptoms | No (980); Yes (230); I have no idea (216) | 0 |
| 17 | friends’ houses at night | No, I don't (788); Sometimes (321); Yes, often I do. (317) | 0 |
| 18 | Satisfied with workplace | No (902); Yes (524) | 0 |
| 19 | Case in court | No (1124); Yes (302) | 0 |
| 20 | Living with drug user | No (946); Yes (470); Not sure (10) | 0 |
| 21 | Smoking | Yes, every day. (652); Yes, occasionally (408); No, I don't (366) | 0 |
| 22 | Ever taken drug | Yes (1070); No (355) | 1 |
| 23 | Friends influence | No, they don't (978); Yes, often they do (448) | 0 |
| 24 | If chance given to taste drugs | no, i'll not (691); I'll try (368); i don't know/ confused (367) | 0 |
| 25 | Easy to control use of drug | No, It's not possible (981); Yes, It's possible (445) | 0 |
| 26 | Frequency of drug usage | Regularly (605); Never/ Not applicable (351); Occasionally (252); Once/twice a week (217) | 1 |

## Cleaning decisions used in the analysis (raw file is never edited)
- *Family relationship*: 'Communicaiton gap' (159) and 'Communcaiton gap' (15) are misspellings of the same answer and are merged as 'Communication gap'.
- *Mental/emotional problem* (234 blank), *no. of friends* (123 blank), *Addicted person in family* (2 blank): labelled 'Not reported'.
- *Ever taken drug*: one blank (row 554 of the file, counting the header as row 1). That respondent also has a blank *Frequency of drug usage* but reports withdrawal symptoms; the earlier thesis analysis counted the row as 'Yes', and doing the same reproduces its chi-square values exactly. `--missing-outcome drop` removes the row instead.
- 20 exact duplicate rows are kept: the file has no respondent ID and identical categorical answers can be genuine.
- *Frequency of drug usage* restates the outcome ('Never / Not applicable' means No) and is not tested against it. *Withdrawal symptoms*, *Easy to control use of drug* and *Enjoyable with-* describe drug use itself and are left out of the predictive model.
