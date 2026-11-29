# Diabetes Program Cohort Analysis

A Python script that analyzes simulated follow-up data for 12 patients with diabetes: 6 in a care program and 6 receiving usual care, followed for up to 9 months. The measure is HbA1c, a blood test that reflects average blood sugar over about 3 months (lower is better, and below 7.0% is a common general target).

## How it works
1. **Long table:** one row per patient visit (patient, group, date, HbA1c), with visits about 3 months apart plus small date offsets to mimic real scheduling
2. **MultiIndex:** indexes the data by patient and visit date, sorted so each patient's visits are in order
3. **Baseline and change:** attaches each patient's first visit date and first HbA1c to all of their rows, then calculates the change from baseline and snaps each visit to the nearest 3-month window (0, 3, 6, 9)
4. **Cohort tables:** patients followed per group and window, retention (the share of baseline patients still being seen), and average change from baseline
5. **Fairness checks:** compares baseline HbA1c between groups, and repeats the analysis using only patients who stayed the full 9 months
6. **Outcome:** the share of patients with HbA1c below 7.0 at their last visit

## Example results (sample data)

| | Month 0 | Month 3 | Month 6 | Month 9 |
|---|---|---|---|---|
| **Patients followed** (both groups) | 6 | 6 | 5 | 4 |
| **Retention** (both groups) | 100% | 100% | 83.3% | 66.7% |
| **Avg. HbA1c change, Program** | 0 | -0.65 | -1.36 | -1.85 |
| **Avg. HbA1c change, Usual care** | 0 | -0.10 | -0.32 | -0.35 |

- Baseline HbA1c was nearly identical: 9.00 (Program) vs 8.98 (Usual care)
- Completers only (patients followed 9 months): the results barely change (Program -1.85, Usual care -0.35 at month 9)
- HbA1c below 7.0 at last visit: Program 3 of 6 (50%), Usual care 0 of 6 (0%)

In this simulated data, the program group improved about 1.5 points more than usual care by month 9, the groups started equal, and dropout was identical. With 6 patients per group, though, this illustrates the method and is not evidence that a program works.

## How to run
```bash
python cohort_analysis.py
```

## What I learned
- Putting repeated measurements into a long format (one row per visit)
- Setting and sorting a MultiIndex, using `get_level_values()`, and grouping by an index level
- Using `transform()` to attach a per-patient value (like baseline) to every row of that patient
- Binning irregular visit dates into 3-month windows by rounding
- Building cohort tables with `.groupby().size().unstack()` and calculating retention by dividing by the month-0 column
- Why checking baseline balance and running a completers-only analysis matters, since patients who drop out can change the results
- Using `.tail(1)` per patient to get the last visit, which is only correct because the index is sorted
- Summarizing a True/False column with `.agg(["sum", "count", "mean"])`

## Limitations
- **Educational only, not medical advice.** All data is simulated. Real HbA1c targets are individualized.
- With 6 patients per group (4 by month 9), there are no statistical tests or confidence intervals, and the differences could easily be chance.
- This is not a randomized trial. If patients chose their group, differences could come from who joined, not from the program.
- "Last visit" compares patients at different time points (some left at month 3 or 6). Here it's balanced, with 2 early leavers per group, but it might not be otherwise.
- The code assumes at most one visit per 3-month window.

## Dependencies
Requires pandas:
```bash
pip install pandas
```
