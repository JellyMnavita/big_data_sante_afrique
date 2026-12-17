{{
  config(
    materialized='table',
    tags=['marts', 'dimension', 'gold']
  )
}}

/*
  Dimension Pays — attributs démographiques / socio-économiques (SCD Type 1).
  Une ligne par iso_code (dernier snapshot non agrégé).
*/

with ranked as (
    select
        iso_code,
        continent,
        location as country_name,
        population,
        population_density,
        median_age,
        gdp_per_capita,
        life_expectancy,
        human_development_index,
        row_number() over (
            partition by iso_code
            order by report_date desc
        ) as rn
    from {{ ref('stg_owid_covid') }}
    where is_aggregate = false
      and continent is not null
)

select
    iso_code as country_sk,
    iso_code,
    continent,
    country_name,
    population,
    population_density,
    median_age,
    gdp_per_capita,
    life_expectancy,
    human_development_index,
    case when iso_code = '{{ var("rdc_iso") }}' then true else false end as is_rdc,
    case when continent = 'Africa' then true else false end as is_africa
from ranked
where rn = 1
