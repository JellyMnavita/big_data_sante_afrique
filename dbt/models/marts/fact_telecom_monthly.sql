{{
  config(
    materialized='table',
    partition_by={
      "field": "report_date",
      "data_type": "date",
      "granularity": "month"
    },
    cluster_by=['region', 'iso_code'],
    tags=['marts', 'fact', 'gold', 'telecom']
  )
}}

/*
  Table de faits — grain: (pays, mois).
  Partitionnement temporel + clustering region/iso pour dashboards Afrique/RDC.
*/

with base as (
    select *
    from {{ ref('stg_telecom_indicators') }}
)

select
    to_hex(md5(concat(iso_code, '|', cast(report_date as string)))) as telecom_sk,
    iso_code,
    country_name,
    region,
    report_date,
    year,
    month,
    mobile_subs_per_100,
    internet_users_pct,
    fixed_broadband_per_100,
    arpu_usd,
    data_traffic_pb,
    active_subscribers_millions,
    churn_rate_pct,
    population,
    is_rdc,
    is_africa,
    -- écart digital : mobile élevé mais internet bas = opportunité data
    case
        when mobile_subs_per_100 is not null and internet_users_pct is not null
        then mobile_subs_per_100 - internet_users_pct
        else null
    end as mobile_internet_gap
from base
