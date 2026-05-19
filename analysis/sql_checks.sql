-- BigQuery governance readiness checks.
-- These queries are written in BigQuery-style SQL and mirror the synthetic CSV outputs in this portfolio artifact.

-- 1. Table catalog and freshness profile from INFORMATION_SCHEMA.
select
  table_catalog as project_id,
  table_schema as dataset_name,
  table_name,
  table_type,
  creation_time,
  ddl
from `analytics-prod.region-us`.INFORMATION_SCHEMA.TABLES
where table_schema not like '_%'
order by table_schema, table_name;

-- 2. Column documentation coverage by table.
select
  table_catalog as project_id,
  table_schema as dataset_name,
  table_name,
  count(*) as column_count,
  countif(description is null or trim(description) = '') as missing_column_descriptions,
  safe_divide(
    countif(description is not null and trim(description) != ''),
    count(*)
  ) as definition_coverage_pct
from `analytics-prod.region-us`.INFORMATION_SCHEMA.COLUMNS
group by 1, 2, 3
order by missing_column_descriptions desc;

-- 3. High-use BI dependency proxy from recent BigQuery jobs.
select
  referenced_table.project_id,
  referenced_table.dataset_id,
  referenced_table.table_id,
  count(*) as monthly_query_count,
  count(distinct user_email) as distinct_query_users,
  sum(total_bytes_processed) / pow(1024, 4) as tib_processed
from `analytics-prod.region-us`.INFORMATION_SCHEMA.JOBS_BY_PROJECT,
unnest(referenced_tables) as referenced_table
where creation_time >= timestamp_sub(current_timestamp(), interval 30 day)
  and job_type = 'QUERY'
  and state = 'DONE'
group by 1, 2, 3
order by monthly_query_count desc;

-- 4. Quality exception queue from a governed checks table.
select
  asset_id,
  check_type,
  status,
  severity,
  expected_rule,
  observed_value,
  remediation_owner
from governance_control.quality_checks
where status in ('Warning', 'Fail')
order by
  case severity when 'High' then 1 when 'Medium' then 2 else 3 end,
  asset_id;

-- 5. Report logic controls for BI certification.
select
  report_name,
  bi_tool,
  metric_name,
  asset_id,
  definition_status,
  validation_status,
  case
    when validation_status = 'Blocked' then 'Block certification'
    when definition_status != 'Approved' then 'SME review'
    else 'Monitor'
  end as control_action
from governance_control.reporting_logic
order by control_action, report_name;

-- 6. Access review exceptions for sensitive tables.
select
  asset_id,
  principal_group,
  access_level,
  business_purpose,
  last_reviewed,
  review_status,
  policy_exception
from governance_control.access_reviews
where review_status = 'Overdue'
   or policy_exception = 'Yes'
order by last_reviewed;

-- 7. Certification queue scoring view.
with quality as (
  select
    asset_id,
    countif(status = 'Fail') as quality_failures,
    countif(status = 'Warning') as quality_warnings
  from governance_control.quality_checks
  group by 1
),
definitions as (
  select
    asset_id,
    countif(definition_status = 'Missing') as missing_definitions,
    countif(definition_status = 'Needs revision') as definitions_needing_revision
  from governance_control.columns
  group by 1
),
reports as (
  select
    asset_id,
    countif(validation_status = 'Blocked') as blocked_reports
  from governance_control.reporting_logic
  group by 1
),
access as (
  select
    asset_id,
    countif(review_status = 'Overdue') as overdue_access_reviews
  from governance_control.access_reviews
  group by 1
)
select
  a.asset_id,
  concat(a.project_id, '.', a.dataset_name, '.', a.table_name) as full_table_name,
  a.domain,
  a.owner_team,
  a.criticality,
  a.monthly_query_count,
  a.bi_dependency_count,
  coalesce(q.quality_failures, 0) as quality_failures,
  coalesce(d.missing_definitions, 0) as missing_definitions,
  coalesce(r.blocked_reports, 0) as blocked_reports,
  coalesce(ac.overdue_access_reviews, 0) as overdue_access_reviews
from governance_control.assets as a
left join quality as q using (asset_id)
left join definitions as d using (asset_id)
left join reports as r using (asset_id)
left join access as ac using (asset_id)
order by
  quality_failures desc,
  missing_definitions desc,
  blocked_reports desc,
  monthly_query_count desc;
