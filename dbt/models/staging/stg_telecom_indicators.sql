{{
  config(
    materialized='view',
    tags=['staging', 'silver', 'telecom']
  )
}}

with source as (
    select *
    from {{ source('raw', 'telecom_indicators_raw') }}
),

typed as (
    select
        cast(iso_code as string) as iso_code,
        cast(country_name as string) as country_name,
        cast(region as string) as region,
        cast(report_date as date) as report_date,
        cast(year as int64) as year,
        cast(month as int64) as month,
        cast(mobile_subs_per_100 as float64) as mobile_subs_per_100,
        cast(internet_users_pct as float64) as internet_users_pct,
        cast(fixed_broadband_per_100 as float64) as fixed_broadband_per_100,
        cast(arpu_usd as float64) as arpu_usd,
        cast(data_traffic_pb as float64) as data_traffic_pb,
        cast(active_subscribers_millions as float64) as active_subscribers_millions,
        cast(churn_rate_pct as float64) as churn_rate_pct,
        cast(population as int64) as population,
        coalesce(cast(is_rdc as bool), iso_code = '{{ var("rdc_iso") }}') as is_rdc,
        coalesce(cast(is_africa as bool), true) as is_africa,
        cast(ingestion_ts as timestamp) as ingestion_ts
    from source
    where report_date is not null
      and iso_code is not null
)

select * from typed
