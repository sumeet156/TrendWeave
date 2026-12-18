import pandas as pd

df = pd.read_csv("governance/styles_repaired.csv")

print("\nPOSSIBLE PHONE MATCHES")
print("=" * 40)

mask = df["productDisplayName"].fillna("").str.contains(
    r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)",
    regex=True
)

print(df.loc[mask, ["id", "productDisplayName"]].to_string(index=False))

print("\nMISSING PRODUCT NAMES")
print(df.loc[df["productDisplayName"].isna(), ["id", "masterCategory"]].to_string(index=False))

print("\nINVALID OR MISSING YEARS")
years = pd.to_numeric(df["year"], errors="coerce")
print(df.loc[years.isna(), ["id", "year", "productDisplayName"]].to_string(index=False))
