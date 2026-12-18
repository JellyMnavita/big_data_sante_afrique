{{
  config(
    materialized='table',
    tags=['marts', 'dimension', 'gold', 'telecom']
  )
}}

with ranked as (
    select
        iso_code,
        country_name,
        region,
        population,
        mobile_subs_per_100,
        internet_users_pct,
        is_rdc,
        is_africa,
        row_number() over (
            partition by iso_code
            order by report_date desc
        ) as rn
    from {{ ref('stg_telecom_indicators') }}
)

select
    iso_code as country_sk,
    iso_code,
    country_name,
    region,
    population,
    mobile_subs_per_100 as latest_mobile_subs_per_100,
    internet_users_pct as latest_internet_users_pct,
    is_rdc,
    is_africa
from ranked
where rn = 1
