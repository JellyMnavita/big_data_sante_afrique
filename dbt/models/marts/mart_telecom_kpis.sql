{{
  config(
    materialized='table',
    tags=['marts', 'kpi', 'gold', 'telecom']
  )
}}

with base as (
    select *
    from {{ ref('fact_telecom_monthly') }}
),

latest as (
    select max(report_date) as max_date
    from base
),

country_snapshot as (
    select
        'country_snapshot' as grain,
        f.iso_code,
        f.country_name,
        f.region,
        f.report_date as last_report_date,
        cast(null as string) as year_month,
        f.mobile_subs_per_100,
        f.internet_users_pct,
        f.fixed_broadband_per_100,
        f.arpu_usd,
        f.churn_rate_pct,
        f.mobile_internet_gap,
        f.is_rdc
    from base f
    inner join latest d on f.report_date = d.max_date
),

yearly as (
    select
        'yearly_trend' as grain,
        iso_code,
        country_name,
        region,
        cast(null as date) as last_report_date,
        cast(year as string) as year_month,
        avg(mobile_subs_per_100) as mobile_subs_per_100,
        avg(internet_users_pct) as internet_users_pct,
        avg(fixed_broadband_per_100) as fixed_broadband_per_100,
        avg(arpu_usd) as arpu_usd,
        avg(churn_rate_pct) as churn_rate_pct,
        avg(mobile_internet_gap) as mobile_internet_gap,
        max(is_rdc) as is_rdc
    from base
    group by 1, 2, 3, 4, 5
)

select * from country_snapshot
union all
select * from yearly
