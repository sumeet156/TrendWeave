from pathlib import Path
import json
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parent / "TrendWeave"
DATA_FILE = PROJECT / "outputs" / "data" / "clustered_subset_metadata.csv"
REGISTRY_FILE = ROOT / "governance" / "source_registry.json"
REPORT_FILE = ROOT / "reports" / "governance_audit.txt"

# Candidate patterns: these are screening patterns, not proof of personal data.
EMAIL_RE = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)
PHONE_RE = re.compile(
    r"(?<!\w)\+?\d(?:[\s().-]*\d){9,14}(?!\w)"
)

lines = []

def log(message=""):
    lines.append(str(message))
    print(message)

log("TRENDWEAVE DATA GOVERNANCE AUDIT")
log("=" * 48)

if not DATA_FILE.exists():
    raise SystemExit(f"Metadata file not found: {DATA_FILE}")

df = pd.read_csv(DATA_FILE)
log(f"Dataset: {DATA_FILE.name}")
log(f"Rows: {len(df)}")
log(f"Columns: {len(df.columns)}")

required = ["id", "productDisplayName", "timestamp", "cluster"]
missing = [c for c in required if c not in df.columns]

log("\n1. SCHEMA AND QUALITY")
log(f"Missing required columns: {missing or 'None'}")

if "id" in df.columns:
    log(f"Duplicate IDs: {int(df['id'].duplicated().sum())}")

for col in ["productDisplayName", "timestamp", "cluster"]:
    if col in df.columns:
        log(f"Missing {col}: {int(df[col].isna().sum())}")

if "timestamp" in df.columns:
    parsed = pd.to_datetime(df["timestamp"], errors="coerce")
    log(f"Invalid timestamps: {int(parsed.isna().sum())}")

log("\n2. PERSONAL-DATA PATTERN SCREENING")

# Only inspect descriptive text fields. Do not scan IDs, numeric features,
# dates, cluster numbers or similarity scores as phone numbers.
text_fields = [
    c for c in ["productDisplayName", "clean_name", "vlm_text"]
    if c in df.columns
]

email_hits = []
phone_hits = []

for col in text_fields:
    for idx, value in df[col].dropna().astype(str).items():
        if EMAIL_RE.search(value):
            email_hits.append((idx, col))

        for match in PHONE_RE.finditer(value):
            digits = re.sub(r"\D", "", match.group())
            if 10 <= len(digits) <= 15:
                phone_hits.append((idx, col))
                break

log(f"Text fields scanned: {text_fields}")
log(f"Possible email matches: {len(email_hits)}")
log(f"Possible phone matches: {len(phone_hits)}")
log("Candidate matches are not confirmed personal data.")
log("Manual review is required; this scan cannot guarantee complete PII detection.")

log("\n3. SOURCE REGISTRY REVIEW")

if not REGISTRY_FILE.exists():
    log("ERROR: Source registry missing.")
else:
    # utf-8-sig handles files created with a UTF-8 BOM by PowerShell.
    registry = json.loads(REGISTRY_FILE.read_text(encoding="utf-8-sig"))
    sources = registry.get("sources", [])
    log(f"Registered sources: {len(sources)}")

    for source in sources:
        sid = source.get("source_id", "unnamed")
        status = source.get("permission_status", "unknown")
        log(f"- {sid}: permission_status={status}")

        if status != "verified_permitted":
            log("  ACTION: Verify reuse permission before approval.")

        if not source.get("source_url"):
            log("  ACTION: Add original source URL.")

        license_name = str(source.get("license_name", ""))
        if not license_name or "UNKNOWN" in license_name.upper():
            log("  ACTION: Verify and document licence/terms.")

log("\n4. AUDIT CONCLUSION")
log("Data quality checks are preliminary screening results.")
log("This script does not establish legal permission or certify privacy.")
log("Sources with unknown permission must remain unapproved.")
log("Review source identity, terms, attribution and personal-data handling.")

REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
REPORT_FILE.write_text("\n".join(lines), encoding="utf-8")
print(f"\nReport saved: {REPORT_FILE}")
