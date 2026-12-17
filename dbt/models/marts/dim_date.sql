{{
  config(
    materialized='table',
    tags=['marts', 'dimension', 'gold']
  )
}}

/*
  Dimension Temps — calendrier dérivé des dates présentes dans les faits.
*/

with dates as (
    select distinct report_date
    from {{ ref('stg_owid_covid') }}
    where report_date is not null
)

select
    report_date as date_sk,
    report_date,
    extract(year from report_date) as year,
    extract(month from report_date) as month,
    extract(day from report_date) as day,
    extract(dayofweek from report_date) as day_of_week,
    extract(quarter from report_date) as quarter,
    format_date('%Y-%m', report_date) as year_month,
    format_date('%G-W%V', report_date) as iso_week,
    case
        when extract(dayofweek from report_date) in (1, 7) then true
        else false
    end as is_weekend
from dates
