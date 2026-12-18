import json
from pathlib import Path

registry_path = Path("governance/source_registry.json")

if not registry_path.exists():
    print("ERROR: Source registry not found.")
    raise SystemExit(1)

with registry_path.open("r", encoding="utf-8-sig") as file:
    registry = json.load(file)

sources = registry.get("sources", [])
blocked = []

print("\nTRENDWEAVE SOURCE PERMISSION CHECK")
print("=" * 40)

for source in sources:
    source_id = source.get("source_id", "unknown")
    status = source.get("permission_status", "unknown")

    print(f"{source_id}: {status}")

    if status != "verified_permitted":
        blocked.append(source_id)

if blocked:
    print("\nBLOCKED: These sources are not approved:")
    for source_id in blocked:
        print(f"- {source_id}")
    print("\nVerify reuse permission before approving them.")
    raise SystemExit(1)

print("\nPASS: All registered sources are approved.")
