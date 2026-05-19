# Analysis Plan

## Objective

Build a governance readiness queue for BigQuery tables that support enterprise BI reporting. The analysis should help a Data Governance Analyst decide which tables are ready to certify, which need owner validation, and which should be remediated before recurring dashboard use.

## Inputs

1. Table asset catalog from `data/assets.csv`.
2. Column definitions and source-system metadata from `data/columns.csv`.
3. Lineage stages and transform summaries from `data/lineage_map.csv`.
4. Quality control results from `data/quality_checks.csv`.
5. BI report logic and validation status from `data/reporting_logic.csv`.
6. Access review status from `data/access_reviews.csv`.
7. Candidate remediation actions from `data/recommended_actions.csv`.

## Method

1. Aggregate quality checks by table to count failures and warnings.
2. Aggregate column documentation by table to count missing and stale definitions.
3. Join BI report logic to table dependencies to identify blocked reporting assets.
4. Join access reviews to flag overdue reviews and policy exceptions.
5. Calculate readiness score from quality, documentation, lineage, freshness, reporting, and access control signals.
6. Calculate priority score from readiness gap, BI dependency count, open incidents, and criticality.
7. Assign each table to a certification lane: ready, validate, or remediate.

## Outputs

- `governance_readiness_queue.csv`: ranked table queue.
- `documentation_gaps.csv`: table documentation remediation queue.
- `data_quality_queue.csv`: failed and warning quality checks.
- `reporting_logic_controls.csv`: BI report validation control map.
- `summary.json`: metrics used by the UI.
