# Data Dictionary

| Table | Grain | Key fields | Purpose |
|---|---|---|---|
| `data/assets.csv` | BigQuery table asset | `asset_id`, `project_id`, `dataset_name`, `table_name`, `domain`, `owner_team`, `criticality`, `row_count`, `monthly_query_count`, `bi_dependency_count`, `pii_classification`, `definition_coverage_pct`, `lineage_confidence_pct` | Catalog of governed BigQuery tables and operating signals used for certification readiness |
| `data/columns.csv` | Table column | `asset_id`, `column_name`, `data_type`, `classification`, `business_definition`, `definition_status`, `source_system` | Column-level documentation, classification, and source metadata |
| `data/lineage_map.csv` | Asset by pipeline stage | `asset_id`, `upstream_system`, `pipeline_stage`, `dependency_tier`, `transform_logic`, `lineage_confidence_pct`, `owner` | Source-to-table lineage and transformation context |
| `data/quality_checks.csv` | Quality check | `check_id`, `asset_id`, `check_type`, `expected_rule`, `observed_value`, `status`, `severity`, `remediation_owner` | Data quality controls for trusted BI use |
| `data/reporting_logic.csv` | BI report metric | `report_id`, `report_name`, `bi_tool`, `audience`, `asset_id`, `metric_name`, `reporting_logic_summary`, `definition_status`, `refresh_cadence`, `validation_status` | Mapping between BI reports, metric logic, refresh cadence, and governed BigQuery tables |
| `data/access_reviews.csv` | Access grant | `access_id`, `asset_id`, `principal_group`, `access_level`, `business_purpose`, `last_reviewed`, `review_status`, `policy_exception` | Review evidence for sensitive table access and least-privilege controls |
| `data/recommended_actions.csv` | Remediation action | `action_id`, `asset_id`, `action_type`, `business_reason`, `effort_hours`, `expected_readiness_lift`, `status` | Governance action backlog for documentation, quality, and report-logic fixes |
| `analysis/outputs/governance_readiness_queue.csv` | BigQuery table asset | `readiness_score`, `priority_score`, `certification_lane`, `quality_failures`, `missing_definitions`, `blocked_reports`, `overdue_access_reviews` | Ranked queue for certification, owner validation, and remediation |
| `analysis/outputs/documentation_gaps.csv` | BigQuery table asset | `missing_definitions`, `definitions_needing_revision`, `source_systems`, `recommended_owner`, `documentation_priority` | Documentation work queue for table and column definitions |
| `analysis/outputs/data_quality_queue.csv` | Quality exception | `check_type`, `status`, `severity`, `expected_rule`, `observed_value`, `remediation_owner` | Failed and warning checks requiring remediation |
| `analysis/outputs/reporting_logic_controls.csv` | BI report metric | `report_name`, `bi_tool`, `metric_name`, `definition_status`, `validation_status`, `control_action` | BI report logic and validation control map |
