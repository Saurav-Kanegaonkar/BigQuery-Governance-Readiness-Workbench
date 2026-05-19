import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "analysis" / "outputs"


with (OUTPUTS / "governance_readiness_queue.csv").open(newline="") as f:
    queue = list(csv.DictReader(f))

with (OUTPUTS / "summary.json").open() as f:
    summary = json.load(f)

print(
    "Governance readiness: "
    f"{summary['avg_readiness_score']} average score across "
    f"{summary['asset_count']} BigQuery assets"
)
print(
    "Certification lanes: "
    f"{summary['ready_to_certify']} ready, "
    f"{summary['validate_with_owners']} validate, "
    f"{summary['remediate_before_bi']} remediate"
)
print("\nTop remediation queue:")
for row in queue[:10]:
    print(
        f"{row['asset_id']} | {row['certification_lane']} | "
        f"priority={float(row['priority_score']):.1f} | "
        f"readiness={float(row['readiness_score']):.1f} | "
        f"{row['full_table_name']}"
    )
