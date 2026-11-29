import pandas as pd

patients = {
    "P01": ("Program",    "2023-01-09", [9.0, 8.3, 7.5, 6.9]),
    "P02": ("Program",    "2023-01-16", [8.6, 8.1, 7.4, 6.9]),
    "P03": ("Program",    "2023-01-23", [9.4, 8.8, 8.0]),
    "P04": ("Program",    "2023-02-06", [8.2, 7.5, 7.0, 6.7]),
    "P05": ("Program",    "2023-02-13", [10.0, 9.1, 8.5, 7.9]),
    "P06": ("Program",    "2023-02-20", [8.8, 8.3]),
    "P07": ("Usual care", "2023-01-12", [9.1, 9.0, 8.8, 8.9]),
    "P08": ("Usual care", "2023-01-19", [8.5, 8.4, 8.2, 8.3]),
    "P09": ("Usual care", "2023-01-26", [9.6, 9.5, 9.3]),
    "P10": ("Usual care", "2023-02-08", [8.1, 7.9, 7.6, 7.4]),
    "P11": ("Usual care", "2023-02-15", [9.9, 9.7]),
    "P12": ("Usual care", "2023-02-22", [8.7, 8.8, 8.5, 8.4]),
}

# ---------- Build the long table ----------
rows = []
patient_number = 0

for pid, (group, start, values) in patients.items():
    patient_number += 1
    start_date = pd.Timestamp(start)
    jitter = patient_number % 5 - 2

    for i in range(len(values)):
        if i == 0:
            days = 0
        else:
            days = i * 91 + jitter
        rows.append({
            "patient_id": pid,
            "group": group,
            "visit_date": start_date + pd.Timedelta(days=days),
            "hba1c": values[i],
        })

df = pd.DataFrame(rows)

# ---------- MultiIndex ----------
df = df.set_index(["patient_id", "visit_date"]).sort_index()

# ---------- Baseline, time since baseline, change ----------
df["visit_date"] = df.index.get_level_values("visit_date")
df["baseline_date"] = df.groupby(level="patient_id")["visit_date"].transform("min")

months = (df["visit_date"] - df["baseline_date"]).dt.days / 30.44
df["visit_month"] = ((months / 3).round() * 3).astype(int)

df["baseline_hba1c"] = df.groupby(level="patient_id")["hba1c"].transform("first")
df["change"] = (df["hba1c"] - df["baseline_hba1c"]).round(2)

# ---------- Cohort tables ----------
n_patients = df.groupby(["group", "visit_month"]).size().unstack()
retention = (n_patients.div(n_patients[0], axis=0) * 100).round(1)
mean_change = df.groupby(["group", "visit_month"])["change"].mean().unstack().round(2)

print("PATIENTS FOLLOWED")
print(n_patients)
print("\nRETENTION (%)")
print(retention)
print("\nAVERAGE HbA1c CHANGE FROM BASELINE")
print(mean_change)

# ---------- Fairness checks ----------
print("\nBASELINE HbA1c BY GROUP")
print(df[df["visit_month"] == 0].groupby("group")["hba1c"].mean().round(2))

months_followed = df.groupby(level="patient_id")["visit_month"].transform("max")
completers = df[months_followed == 9]
print("\nCOMPLETERS ONLY: AVERAGE CHANGE")
print(completers.groupby(["group", "visit_month"])["change"].mean().unstack().round(2))

# ---------- Outcome ----------
last_visit = df.groupby(level="patient_id").tail(1).copy()
last_visit["at_target"] = last_visit["hba1c"] < 7.0
print("\nREACHED HbA1c < 7.0 AT LAST VISIT")
print(last_visit.groupby("group")["at_target"].agg(["sum", "count", "mean"]))