import pandas as pd
from pathlib import Path

clean = pd.read_csv("governance/styles_clean.csv")
old_quarantine = pd.read_csv("governance/styles_quarantine.csv")
missing_images = pd.read_csv("governance/missing_images.csv")

missing_images["quarantine_reason"] = "No matching image filename"

final_clean = clean[
    ~clean["id"].astype("Int64").isin(missing_images["id"].astype("Int64"))
].copy()

final_quarantine = pd.concat(
    [old_quarantine, missing_images],
    ignore_index=True
)

final_clean.to_csv("governance/styles_final.csv", index=False)
final_quarantine.to_csv("governance/styles_final_quarantine.csv", index=False)

print("\nFINAL DATASET REPORT")
print("=" * 40)
print("Original records:", 44446)
print("Final demo-ready records:", len(final_clean))
print("Total quarantined records:", len(final_quarantine))
print("Image filename matches:", len(final_clean))
print("Final dataset: governance/styles_final.csv")
print("Final quarantine: governance/styles_final_quarantine.csv")
