import os
import pandas as pd
from pathlib import Path

root = Path.home() / ".cache/kagglehub/datasets/paramaggarwal/fashion-product-images-small/versions/1"

csv_path = Path("governance/styles_clean.csv")
df = pd.read_csv(csv_path)

image_dirs = [
    root / "images",
    root / "myntradataset" / "images"
]

available = set()
extensions = {".jpg", ".jpeg", ".png", ".webp"}

for folder in image_dirs:
    if not folder.exists():
        print("Folder not found:", folder)
        continue

    print("Checking:", folder)

    for current, dirs, files in os.walk(folder):
        for filename in files:
            path = Path(filename)
            if path.suffix.lower() in extensions:
                available.add(path.stem)

ids = df["id"].astype("Int64").astype(str)
missing_mask = ~ids.isin(available)

missing = df.loc[missing_mask].copy()
matched = len(df) - len(missing)

missing.to_csv("governance/missing_images.csv", index=False)

print("\nIMAGE AVAILABILITY REPORT")
print("=" * 40)
print("Clean metadata records:", len(df))
print("Unique image files found:", len(available))
print("Records with matching images:", matched)
print("Records without images:", len(missing))
print("Image match percentage:", round(matched / len(df) * 100, 2), "%")
print("Missing image report: governance/missing_images.csv")
