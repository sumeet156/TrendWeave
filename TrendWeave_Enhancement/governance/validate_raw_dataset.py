import pandas as pd
import re
from pathlib import Path

p = Path("governance/styles_repaired.csv")
df = pd.read_csv(p)

print("\nTRENDWEAVE RAW DATA VALIDATION")
print("=" * 40)
print("Total records:", len(df))
print("Total columns:", len(df.columns))
print("Duplicate IDs:", df["id"].duplicated().sum())
print("Missing IDs:", df["id"].isna().sum())
print("Missing product names:", df["productDisplayName"].isna().sum())
print("Duplicate complete rows:", df.duplicated().sum())

years = pd.to_numeric(df["year"], errors="coerce")
print("Invalid or missing years:", years.isna().sum())
print("Year range:", years.min(), "-", years.max())

emails = df["productDisplayName"].fillna("").str.findall(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
).explode().dropna()

phones = df["productDisplayName"].fillna("").str.findall(
    r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)"
).explode().dropna()

print("Possible email matches:", len(emails))
print("Possible phone matches:", len(phones))
print("\nCategory distribution:")
print(df["masterCategory"].value_counts().to_string())
print("\nNote: Pattern screening is preliminary, not proof of PII removal.")
