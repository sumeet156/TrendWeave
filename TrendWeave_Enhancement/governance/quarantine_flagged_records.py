import pandas as pd
from pathlib import Path

source = Path("governance/styles_repaired.csv")
df = pd.read_csv(source)

missing_name = df["productDisplayName"].isna()
invalid_year = pd.to_numeric(df["year"], errors="coerce").isna()

quarantine = df[missing_name | invalid_year].copy()
clean = df[~(missing_name | invalid_year)].copy()

quarantine["quarantine_reason"] = ""
quarantine.loc[missing_name[missing_name].index, "quarantine_reason"] = "Missing product name"
quarantine.loc[invalid_year[invalid_year].index, "quarantine_reason"] = "Missing or invalid year"

clean.to_csv("governance/styles_clean.csv", index=False)
quarantine.to_csv("governance/styles_quarantine.csv", index=False)

print("Original records:", len(df))
print("Clean records:", len(clean))
print("Quarantined records:", len(quarantine))
print("Clean file: governance/styles_clean.csv")
print("Quarantine file: governance/styles_quarantine.csv")
