import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path


random.seed(42)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUTS = ROOT / "analysis" / "outputs"
DATA.mkdir(exist_ok=True)
OUTPUTS.mkdir(parents=True, exist_ok=True)

DOMAINS = [
    ("Revenue Operations", "crm", "Salesforce"),
    ("Customer Experience", "cx", "Zendesk"),
    ("Finance", "finance", "ERP"),
    ("Marketing", "marketing", "Ad platforms"),
    ("Product Analytics", "product", "Event stream"),
    ("Supply Chain", "supply_chain", "Order management"),
]

TABLE_PATTERNS = [
    ("account_daily_snapshot", "fact", 0.72, 4),
    ("customer_profile_dim", "dimension", 0.84, 12),
    ("subscription_events", "fact", 0.66, 2),
    ("campaign_performance_daily", "mart", 0.76, 6),
    ("support_case_fact", "fact", 0.70, 4),
    ("invoice_line_items", "fact", 0.78, 8),
    ("product_usage_events", "event", 0.58, 1),
    ("executive_kpi_mart", "mart", 0.88, 6),
]

COLUMNS = [
    ("customer_id", "STRING", "Confidential", "Unique customer identifier"),
    ("account_id", "STRING", "Internal", "Unique account identifier"),
    ("event_timestamp", "TIMESTAMP", "Internal", "Event capture timestamp"),
    ("reporting_date", "DATE", "Internal", "Date used for BI reporting"),
    ("gross_revenue", "NUMERIC", "Confidential", "Gross recognized revenue"),
    ("net_revenue", "NUMERIC", "Confidential", "Revenue after credits and adjustments"),
    ("active_users", "INTEGER", "Internal", "Distinct active users by reporting date"),
    ("region", "STRING", "Internal", "Business region"),
    ("segment", "STRING", "Internal", "Customer or operating segment"),
    ("source_updated_at", "TIMESTAMP", "Internal", "Source system update timestamp"),
]

BI_TOOLS = ["Power BI", "Looker", "Tableau"]
STATUSES = ["Pass", "Warning", "Fail"]
REVIEW_STATUSES = ["Current", "Due in 30 days", "Overdue"]


def write_csv(path, rows, fieldnames):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def bounded(value, low, high):
    return max(low, min(high, value))


def build_sources():
    assets = []
    columns = []
    lineage = []
    quality = []
    reporting = []
    access = []
    actions = []
    today = date(2026, 5, 18)
    asset_id = 1

    for domain, dataset_prefix, source_system in DOMAINS:
        for table_name, asset_type, base_quality, sla_hours in TABLE_PATTERNS:
            asset_key = f"BQ{asset_id:03d}"
            certified = random.choices(
                ["Certified", "Candidate", "Not certified"], weights=[42, 34, 24]
            )[0]
            owner_team = random.choice(["Analytics", "Data Platform", "BI COE", "Domain Ops"])
            criticality = random.choice(["Tier 1", "Tier 2", "Tier 3"])
            row_count = random.randint(8_000_000, 740_000_000)
            monthly_queries = random.randint(90, 4100)
            bi_dependency = random.randint(1, 14)
            pii = random.choice(["None", "Internal", "Confidential", "Restricted"])
            freshness = bounded(random.gauss(92, 9), 62, 100)
            doc_coverage = bounded(random.gauss(base_quality * 100, 13), 38, 100)
            lineage_conf = bounded(random.gauss(82, 14), 35, 100)
            open_incidents = random.randint(0, 8)

            assets.append(
                {
                    "asset_id": asset_key,
                    "project_id": "analytics-prod",
                    "dataset_name": f"{dataset_prefix}_curated",
                    "table_name": table_name,
                    "asset_type": asset_type,
                    "domain": domain,
                    "owner_team": owner_team,
                    "steward": random.choice(
                        ["Data Governance", "Revenue Analytics", "BI COE", "Platform Steward"]
                    ),
                    "criticality": criticality,
                    "row_count": row_count,
                    "monthly_query_count": monthly_queries,
                    "bi_dependency_count": bi_dependency,
                    "pii_classification": pii,
                    "freshness_sla_hours": sla_hours,
                    "freshness_attainment_pct": round(freshness, 1),
                    "definition_coverage_pct": round(doc_coverage, 1),
                    "lineage_confidence_pct": round(lineage_conf, 1),
                    "open_incidents": open_incidents,
                    "certified_status": certified,
                }
            )

            source_column_count = random.randint(6, 10)
            for ordinal, column in enumerate(COLUMNS[:source_column_count], start=1):
                name, dtype, classification, definition = column
                definition_status = random.choices(
                    ["Approved", "Needs revision", "Missing"],
                    weights=[int(doc_coverage), 18, max(1, 100 - int(doc_coverage))],
                )[0]
                columns.append(
                    {
                        "asset_id": asset_key,
                        "column_name": name,
                        "ordinal_position": ordinal,
                        "data_type": dtype,
                        "classification": classification if pii != "None" else "Internal",
                        "business_definition": definition if definition_status != "Missing" else "",
                        "definition_status": definition_status,
                        "source_system": source_system,
                    }
                )

            for stage in ["raw ingest", "standardized model", "curated mart"]:
                lineage.append(
                    {
                        "asset_id": asset_key,
                        "upstream_system": source_system,
                        "pipeline_stage": stage,
                        "dependency_tier": random.choice(["Primary", "Secondary", "Reference"]),
                        "transform_logic": random.choice(
                            [
                                "deduplicate by source key and latest update timestamp",
                                "standardize business keys and reporting dates",
                                "apply metric logic for BI semantic layer",
                                "join reference dimensions and filter invalid records",
                            ]
                        ),
                        "lineage_confidence_pct": round(bounded(random.gauss(lineage_conf, 8), 20, 100), 1),
                        "owner": owner_team,
                    }
                )

            for check_type in ["freshness", "completeness", "uniqueness", "schema drift", "accepted values"]:
                status = random.choices(STATUSES, weights=[64, 24, 12])[0]
                quality.append(
                    {
                        "check_id": f"QC{len(quality) + 1:04d}",
                        "asset_id": asset_key,
                        "check_type": check_type,
                        "expected_rule": {
                            "freshness": f"loaded within {sla_hours} hours",
                            "completeness": "required fields are at least 98 percent populated",
                            "uniqueness": "business key duplicate rate is below 0.5 percent",
                            "schema drift": "no unapproved column additions or type changes",
                            "accepted values": "controlled fields match approved domain values",
                        }[check_type],
                        "observed_value": round(bounded(random.gauss(94, 9), 55, 100), 1),
                        "status": status,
                        "severity": "High" if status == "Fail" else random.choice(["Medium", "Low"]),
                        "last_run_date": str(today - timedelta(days=random.randint(0, 10))),
                        "remediation_owner": owner_team,
                    }
                )

            report_count = random.randint(1, 4)
            for report_index in range(report_count):
                metric = random.choice(
                    [
                        "Net revenue",
                        "Customer retention",
                        "Pipeline coverage",
                        "Case resolution time",
                        "Active product usage",
                        "Order cycle time",
                    ]
                )
                reporting.append(
                    {
                        "report_id": f"RPT{len(reporting) + 1:04d}",
                        "report_name": f"{domain} {metric} Review",
                        "bi_tool": random.choice(BI_TOOLS),
                        "audience": random.choice(["Executive", "Operations", "Finance", "Sales", "Product"]),
                        "asset_id": asset_key,
                        "metric_name": metric,
                        "reporting_logic_summary": random.choice(
                            [
                                "calendar month aggregation with late-arriving adjustment",
                                "rolling 30 day active population with deleted event exclusion",
                                "bookings to revenue bridge with credit memo exclusion",
                                "case lifecycle duration using closed timestamp and business calendar",
                            ]
                        ),
                        "definition_status": random.choice(["Approved", "Needs revision", "Missing"]),
                        "refresh_cadence": random.choice(["Hourly", "Daily", "Weekly"]),
                        "validation_status": random.choice(["Validated", "Needs SME review", "Blocked"]),
                        "owner": random.choice(["BI COE", "Analytics", "Domain Ops"]),
                    }
                )

            for access_level in ["Viewer", "Editor", "Service account"]:
                review_status = random.choices(REVIEW_STATUSES, weights=[60, 24, 16])[0]
                access.append(
                    {
                        "access_id": f"ACC{len(access) + 1:04d}",
                        "asset_id": asset_key,
                        "principal_group": f"{dataset_prefix}-{access_level.lower().replace(' ', '-')}",
                        "access_level": access_level,
                        "business_purpose": random.choice(
                            [
                                "recurring executive reporting",
                                "self-service BI analysis",
                                "pipeline orchestration",
                                "finance close reconciliation",
                            ]
                        ),
                        "last_reviewed": str(today - timedelta(days=random.randint(12, 240))),
                        "review_status": review_status,
                        "policy_exception": "Yes" if review_status == "Overdue" and pii in ["Confidential", "Restricted"] else "No",
                    }
                )

            for action_type in ["document definitions", "fix quality rule", "confirm report logic"]:
                actions.append(
                    {
                        "action_id": f"ACT{len(actions) + 1:04d}",
                        "asset_id": asset_key,
                        "action_type": action_type,
                        "business_reason": random.choice(
                            [
                                "high BI dependency and open quality risk",
                                "missing metric definition blocks dashboard certification",
                                "access review is overdue for sensitive data",
                                "lineage confidence is too low for recurring reporting",
                            ]
                        ),
                        "effort_hours": random.randint(4, 36),
                        "expected_readiness_lift": round(random.uniform(3.5, 16.5), 1),
                        "status": random.choice(["Proposed", "Ready", "In progress"]),
                    }
                )

            asset_id += 1

    return assets, columns, lineage, quality, reporting, access, actions


def score_outputs(assets, columns, lineage, quality, reporting, access, actions):
    quality_by_asset = {}
    for row in quality:
        quality_by_asset.setdefault(row["asset_id"], []).append(row)

    columns_by_asset = {}
    for row in columns:
        columns_by_asset.setdefault(row["asset_id"], []).append(row)

    reports_by_asset = {}
    for row in reporting:
        reports_by_asset.setdefault(row["asset_id"], []).append(row)

    access_by_asset = {}
    for row in access:
        access_by_asset.setdefault(row["asset_id"], []).append(row)

    queue = []
    doc_gaps = []
    report_controls = []
    quality_queue = []

    for asset in assets:
        asset_id = asset["asset_id"]
        q_rows = quality_by_asset[asset_id]
        c_rows = columns_by_asset[asset_id]
        r_rows = reports_by_asset.get(asset_id, [])
        a_rows = access_by_asset[asset_id]
        fail_count = sum(1 for r in q_rows if r["status"] == "Fail")
        warning_count = sum(1 for r in q_rows if r["status"] == "Warning")
        missing_defs = sum(1 for c in c_rows if c["definition_status"] == "Missing")
        revision_defs = sum(1 for c in c_rows if c["definition_status"] == "Needs revision")
        blocked_reports = sum(1 for r in r_rows if r["validation_status"] == "Blocked")
        stale_access = sum(1 for r in a_rows if r["review_status"] == "Overdue")
        sensitive = asset["pii_classification"] in ["Confidential", "Restricted"]
        readiness = 100
        readiness -= fail_count * 8
        readiness -= warning_count * 3
        readiness -= missing_defs * 4
        readiness -= revision_defs * 2
        readiness -= blocked_reports * 7
        readiness -= stale_access * (6 if sensitive else 3)
        readiness -= max(0, 90 - float(asset["freshness_attainment_pct"])) * 0.28
        readiness -= max(0, 85 - float(asset["lineage_confidence_pct"])) * 0.18
        readiness = round(bounded(readiness, 0, 100), 1)
        priority = round(
            (100 - readiness) * 0.48
            + int(asset["bi_dependency_count"]) * 1.8
            + int(asset["open_incidents"]) * 2.6
            + (10 if asset["criticality"] == "Tier 1" else 4),
            1,
        )
        if readiness >= 82 and fail_count == 0 and blocked_reports == 0:
            lane = "Ready to certify"
        elif readiness >= 68:
            lane = "Validate with owners"
        else:
            lane = "Remediate before BI use"

        queue.append(
            {
                "asset_id": asset_id,
                "full_table_name": f"{asset['project_id']}.{asset['dataset_name']}.{asset['table_name']}",
                "domain": asset["domain"],
                "owner_team": asset["owner_team"],
                "criticality": asset["criticality"],
                "row_count": asset["row_count"],
                "monthly_query_count": asset["monthly_query_count"],
                "bi_dependency_count": asset["bi_dependency_count"],
                "definition_coverage_pct": asset["definition_coverage_pct"],
                "freshness_attainment_pct": asset["freshness_attainment_pct"],
                "lineage_confidence_pct": asset["lineage_confidence_pct"],
                "quality_failures": fail_count,
                "quality_warnings": warning_count,
                "missing_definitions": missing_defs,
                "blocked_reports": blocked_reports,
                "overdue_access_reviews": stale_access,
                "readiness_score": readiness,
                "priority_score": priority,
                "certification_lane": lane,
            }
        )

        if missing_defs or revision_defs:
            doc_gaps.append(
                {
                    "asset_id": asset_id,
                    "full_table_name": f"{asset['project_id']}.{asset['dataset_name']}.{asset['table_name']}",
                    "missing_definitions": missing_defs,
                    "definitions_needing_revision": revision_defs,
                    "source_systems": ", ".join(sorted({c["source_system"] for c in c_rows})),
                    "recommended_owner": asset["steward"],
                    "documentation_priority": "High" if missing_defs >= 3 else "Medium",
                }
            )

        for report in r_rows:
            report_controls.append(
                {
                    "report_id": report["report_id"],
                    "report_name": report["report_name"],
                    "bi_tool": report["bi_tool"],
                    "audience": report["audience"],
                    "asset_id": asset_id,
                    "metric_name": report["metric_name"],
                    "definition_status": report["definition_status"],
                    "validation_status": report["validation_status"],
                    "refresh_cadence": report["refresh_cadence"],
                    "control_action": "Block certification"
                    if report["validation_status"] == "Blocked"
                    else "SME review"
                    if report["definition_status"] != "Approved"
                    else "Monitor",
                }
            )

        for check in q_rows:
            if check["status"] != "Pass":
                quality_queue.append(
                    {
                        "check_id": check["check_id"],
                        "asset_id": asset_id,
                        "check_type": check["check_type"],
                        "status": check["status"],
                        "severity": check["severity"],
                        "expected_rule": check["expected_rule"],
                        "observed_value": check["observed_value"],
                        "remediation_owner": check["remediation_owner"],
                    }
                )

    queue.sort(key=lambda row: float(row["priority_score"]), reverse=True)
    doc_gaps.sort(key=lambda row: (row["documentation_priority"], int(row["missing_definitions"])), reverse=True)
    report_controls.sort(key=lambda row: row["control_action"])
    quality_queue.sort(key=lambda row: (row["severity"], row["status"]), reverse=True)

    summary = {
        "asset_count": len(assets),
        "column_count": len(columns),
        "report_count": len(reporting),
        "quality_check_count": len(quality),
        "avg_readiness_score": round(sum(float(r["readiness_score"]) for r in queue) / len(queue), 1),
        "ready_to_certify": sum(1 for r in queue if r["certification_lane"] == "Ready to certify"),
        "validate_with_owners": sum(1 for r in queue if r["certification_lane"] == "Validate with owners"),
        "remediate_before_bi": sum(1 for r in queue if r["certification_lane"] == "Remediate before BI use"),
        "open_quality_exceptions": len(quality_queue),
        "documentation_gap_assets": len(doc_gaps),
        "blocked_reports": sum(1 for r in report_controls if r["validation_status"] == "Blocked"),
        "overdue_access_reviews": sum(1 for r in access if r["review_status"] == "Overdue"),
    }

    return queue, doc_gaps, report_controls, quality_queue, summary


def main():
    assets, columns, lineage, quality, reporting, access, actions = build_sources()
    queue, doc_gaps, report_controls, quality_queue, summary = score_outputs(
        assets, columns, lineage, quality, reporting, access, actions
    )

    write_csv(DATA / "assets.csv", assets, list(assets[0].keys()))
    write_csv(DATA / "columns.csv", columns, list(columns[0].keys()))
    write_csv(DATA / "lineage_map.csv", lineage, list(lineage[0].keys()))
    write_csv(DATA / "quality_checks.csv", quality, list(quality[0].keys()))
    write_csv(DATA / "reporting_logic.csv", reporting, list(reporting[0].keys()))
    write_csv(DATA / "access_reviews.csv", access, list(access[0].keys()))
    write_csv(DATA / "recommended_actions.csv", actions, list(actions[0].keys()))

    write_csv(OUTPUTS / "governance_readiness_queue.csv", queue, list(queue[0].keys()))
    write_csv(OUTPUTS / "documentation_gaps.csv", doc_gaps, list(doc_gaps[0].keys()))
    write_csv(OUTPUTS / "reporting_logic_controls.csv", report_controls, list(report_controls[0].keys()))
    write_csv(OUTPUTS / "data_quality_queue.csv", quality_queue, list(quality_queue[0].keys()))
    (OUTPUTS / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
