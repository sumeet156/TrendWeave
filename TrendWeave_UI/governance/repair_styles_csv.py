import csv
from pathlib import Path

source = Path.home() / ".cache/kagglehub/datasets/paramaggarwal/fashion-product-images-small/versions/1/styles.csv"
output = Path("governance/styles_repaired.csv")
rejected = Path("governance/styles_rejected.csv")

output.parent.mkdir(parents=True, exist_ok=True)

total = 0
repaired = 0
rejected_count = 0

with source.open("r", encoding="utf-8-sig", newline="") as fin, \
     output.open("w", encoding="utf-8-sig", newline="") as fout, \
     rejected.open("w", encoding="utf-8-sig", newline="") as frej:

    reader = csv.reader(fin)
    writer = csv.writer(fout)
    reject_writer = csv.writer(frej)

    header = next(reader)
    writer.writerow(header)
    reject_writer.writerow(header)

    for row in reader:
        total += 1

        if len(row) > len(header):
            row = row[:len(header)-1] + [",".join(row[len(header)-1:])]
            repaired += 1

        if len(row) < len(header):
            reject_writer.writerow(row)
            rejected_count += 1
        else:
            writer.writerow(row)

print("CSV REPAIR REPORT")
print("-----------------")
print("Original data rows:", total)
print("Rows repaired:", repaired)
print("Rows rejected:", rejected_count)
print("Corrected CSV:", output)
print("Rejected rows:", rejected)
