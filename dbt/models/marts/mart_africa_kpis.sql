{{
  config(
    materialized='table',
    tags=['marts', 'kpi', 'gold']
  )
}}

/*
  Mart décisionnel — focus Afrique + benchmarking RDC.
  Sert directement le dashboard Streamlit / Looker Studio.
*/

with africa as (
    select *
    from {{ ref('fact_epidemic_daily') }}
    where is_africa = true
),

latest_date as (
    select max(report_date) as max_date
    from africa
),

country_latest as (
    select
        f.iso_code,
        f.country_name,
        f.report_date as last_report_date,
        f.total_cases,
        f.total_deaths,
        f.population,
        f.vaccination_coverage_1dose,
        f.vaccination_coverage_full,
        f.case_fatality_rate,
        f.total_cases_per_million,
        f.total_deaths_per_million,
        f.is_rdc
    from africa f
    inner join latest_date d
        on f.report_date = d.max_date
),

monthly as (
    select
        iso_code,
        country_name,
        format_date('%Y-%m', report_date) as year_month,
        date_trunc(report_date, month) as month_start,
        sum(new_cases) as monthly_new_cases,
        sum(new_deaths) as monthly_new_deaths,
        max(is_rdc) as is_rdc
    from africa
    group by 1, 2, 3, 4
)

select
    'country_snapshot' as grain,
    c.iso_code,
    c.country_name,
    cast(null as string) as year_month,
    cast(null as date) as month_start,
    c.last_report_date,
    c.total_cases,
    c.total_deaths,
    c.population,
    c.vaccination_coverage_1dose,
    c.vaccination_coverage_full,
    c.case_fatality_rate,
    c.total_cases_per_million,
    c.total_deaths_per_million,
    cast(null as float64) as monthly_new_cases,
    cast(null as float64) as monthly_new_deaths,
    c.is_rdc
from country_latest c

union all

select
    'monthly_trend' as grain,
    m.iso_code,
    m.country_name,
    m.year_month,
    m.month_start,
    cast(null as date) as last_report_date,
    cast(null as float64) as total_cases,
    cast(null as float64) as total_deaths,
    cast(null as float64) as population,
    cast(null as float64) as vaccination_coverage_1dose,
    cast(null as float64) as vaccination_coverage_full,
    cast(null as float64) as case_fatality_rate,
    cast(null as float64) as total_cases_per_million,
    cast(null as float64) as total_deaths_per_million,
    m.monthly_new_cases,
    m.monthly_new_deaths,
    m.is_rdc
from monthly m
