# BigQuery Governance Readiness Workbench

A portfolio artifact for a Data Governance Analyst role in a cloud data warehouse and enterprise BI environment. The workbench shows how BigQuery metadata, table documentation, data quality checks, access reviews, lineage evidence, and dashboard reporting logic can be turned into a practical certification queue.

The artifact is intentionally more than a dashboard. It demonstrates SQL-based governance thinking, documentation discipline, BI control mapping, and stakeholder-ready prioritization for large, complex datasets.

## Screenshots

![Executive readiness queue](docs/images/dashboard.png)

**Executive readiness queue:** ranks governed BigQuery tables by certification lane, readiness score, BI dependency, documentation gaps, quality failures, access review exposure, and query volume.

![Metadata and lineage workbench](docs/images/metadata.png)

**Metadata and lineage workbench:** identifies missing or weak table and column definitions, source systems, remediation owners, and open quality exceptions that block trusted reporting.

![Reporting controls](docs/images/reporting.png)

**Reporting controls:** maps Power BI, Tableau, and Looker reports to governed BigQuery assets, metric definitions, refresh cadence, validation status, and control actions.

## What This Demonstrates

- Strong SQL orientation using BigQuery-style `INFORMATION_SCHEMA` patterns for metadata, table, column, job, and access review checks.
- Governance documentation across data definitions, source systems, tables, report logic, lineage, owners, and certification lanes.
- Analysis of large, complex data warehouse assets through row counts, query volume, BI dependencies, quality failures, and access review risk.
- BI readiness thinking for Power BI, Tableau, and Looker reports that depend on shared semantic definitions.
- Clear communication of governance risk to technical teams, analysts, BI owners, and business stakeholders.

## Artifact Surfaces

1. **Executive readiness queue:** prioritizes BigQuery tables for certification, owner validation, or remediation before recurring BI use.
2. **Metadata and lineage workbench:** connects table and column documentation gaps to source systems, lineage confidence, and quality exceptions.
3. **Reporting logic control map:** ties BI reports and metrics to governed warehouse assets, refresh cadence, definition status, and validation actions.
4. **Evidence layer:** includes generated CSV outputs, SQL checks, a transparent scoring script, data dictionary, and executive findings.

## Data

All data in this repository is synthetic and labeled as synthetic. It does not represent real company performance, real customer data, real access permissions, or real BI usage.

The synthetic data is modeled on common enterprise BigQuery governance structures:

- 48 BigQuery table assets across revenue operations, customer experience, finance, marketing, product analytics, and supply chain domains.
- 383 column records with data types, classifications, source systems, business definitions, and definition status.
- 144 lineage records across raw ingest, standardized model, and curated mart stages.
- 240 data quality checks covering freshness, completeness, uniqueness, schema drift, and accepted values.
- 110 BI report logic records across Power BI, Tableau, and Looker.
- 144 access review records for viewer, editor, and service account permissions.
- 144 recommended governance actions with effort and expected readiness lift.

Generated datasets:

| File | Grain | Purpose |
|---|---:|---|
| `data/assets.csv` | BigQuery table asset | Table catalog, ownership, criticality, row volume, query volume, BI dependencies, classification, and certification status |
| `data/columns.csv` | Table column | Column definitions, data types, source systems, classification, and definition status |
| `data/lineage_map.csv` | Asset by pipeline stage | Source-to-table lineage, transform logic, dependency tier, confidence, and owner |
| `data/quality_checks.csv` | Quality check | Freshness, completeness, uniqueness, schema drift, accepted value checks, status, severity, and owner |
| `data/reporting_logic.csv` | BI report metric | BI tool, audience, metric, table dependency, reporting logic, cadence, and validation status |
| `data/access_reviews.csv` | Access grant | Principal group, access level, business purpose, review status, and policy exception flag |
| `data/recommended_actions.csv` | Remediation action | Governance action backlog with business reason, effort, expected lift, and status |

Analysis outputs:

| File | Purpose |
|---|---|
| `analysis/outputs/governance_readiness_queue.csv` | Ranked table certification and remediation queue |
| `analysis/outputs/documentation_gaps.csv` | Tables with missing or weak business definitions |
| `analysis/outputs/data_quality_queue.csv` | Failed and warning quality checks requiring remediation |
| `analysis/outputs/reporting_logic_controls.csv` | BI report logic and validation control map |
| `analysis/outputs/summary.json` | Summary metrics used by the browser workbench |

## Scoring Method

The scoring model is transparent and interview-defensible. It starts each asset at 100 readiness points, then subtracts risk for:

- Failed and warning quality checks.
- Missing or stale column definitions.
- BI reports blocked by unclear metric logic.
- Overdue access reviews, weighted more heavily for sensitive data.
- Freshness SLA gaps and low lineage confidence.

The priority score then combines the readiness gap with BI dependency count, open incidents, and criticality. Each table lands in one of three certification lanes:

- `Ready to certify`
- `Validate with owners`
- `Remediate before BI use`

## Run Locally

```bash
npm run generate
npm run analyze
npm start
```

Then open `http://127.0.0.1:4173`.

## Scope

This artifact does:

- Show a realistic governance readiness model for BigQuery-backed enterprise BI reporting.
- Provide synthetic data, generation logic, analysis outputs, SQL checks, documentation, and a working browser UI.
- Demonstrate how table metadata, definitions, source systems, quality checks, access review status, and reporting logic can be governed together.

This artifact does not:

- Use real confidential, proprietary, personal, customer, employee, or company data.
- Claim to represent actual performance from any organization.
- Connect to a live BigQuery project.
- Replace production governance tooling, security review, privacy review, or formal data catalog administration.

## Repository Map

```text
data/                         Synthetic source and operating datasets
analysis/                     SQL checks, findings, and generated outputs
scripts/generate_governance_data.py
scripts/score_operating_data.py
src/                          Browser UI JavaScript and CSS
docs/images/                  Screenshot evidence for artifact surfaces
```
