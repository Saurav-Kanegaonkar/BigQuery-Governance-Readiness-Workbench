# Data Sources

Synthetic source-style data for BigQuery governance readiness and enterprise BI reporting controls.

The data does not represent real company systems, real customers, real permissions, or real report usage. It is modeled on common cloud data warehouse governance structures: table catalogs, column dictionaries, lineage maps, data quality checks, access review logs, BI report dependencies, and remediation backlogs.

## Files

- `assets.csv`: 48 BigQuery table assets with project, dataset, table, domain, owner, criticality, row volume, query volume, BI dependency count, classification, freshness SLA, definition coverage, lineage confidence, incidents, and certification status.
- `columns.csv`: 383 column records with data type, classification, source system, business definition, and definition status.
- `lineage_map.csv`: 144 source-to-table lineage records across raw ingest, standardized model, and curated mart stages.
- `quality_checks.csv`: 240 freshness, completeness, uniqueness, schema drift, and accepted-values checks.
- `reporting_logic.csv`: 110 report metric records across Power BI, Tableau, and Looker.
- `access_reviews.csv`: 144 access grants with review status and policy exception flags.
- `recommended_actions.csv`: 144 governance actions with effort, expected readiness lift, business reason, and status.

## Generation Assumptions

- Row counts range from 8 million to 740 million to mimic large, complex warehouse tables.
- Query volume ranges from 90 to 4,100 monthly queries to represent mixed self-service and executive BI usage.
- Definition coverage, lineage confidence, and freshness attainment are sampled around realistic control-performance bands, then bounded between low and high operating limits.
- Quality outcomes are weighted toward pass, with enough warning and fail records to create a meaningful remediation queue.
- Access review status is weighted toward current, with overdue records included to show governance risk for sensitive assets.
