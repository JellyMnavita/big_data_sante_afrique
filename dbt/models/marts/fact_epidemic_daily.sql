{{
  config(
    materialized='table',
    partition_by={
      "field": "report_date",
      "data_type": "date",
      "granularity": "day"
    },
    cluster_by=['continent', 'iso_code'],
    tags=['marts', 'fact', 'gold']
  )
}}

/*
  Table de faits — grain: (pays, jour).
  Partitionnement temporel + clustering continent/iso pour optimiser les KPIs Afrique/RDC.
*/

with base as (
    select
        iso_code,
        continent,
        location,
        report_date,
        total_cases,
        new_cases,
        new_cases_smoothed,
        total_deaths,
        new_deaths,
        new_deaths_smoothed,
        total_cases_per_million,
        new_cases_per_million,
        total_deaths_per_million,
        new_deaths_per_million,
        reproduction_rate,
        people_vaccinated,
        people_fully_vaccinated,
        total_vaccinations,
        new_vaccinations,
        stringency_index,
        population,
        case
            when population > 0 and people_vaccinated is not null
            then people_vaccinated / population
            else null
        end as vaccination_coverage_1dose,
        case
            when population > 0 and people_fully_vaccinated is not null
            then people_fully_vaccinated / population
            else null
        end as vaccination_coverage_full,
        case
            when total_cases > 0 and total_deaths is not null
            then total_deaths / total_cases
            else null
        end as case_fatality_rate
    from {{ ref('stg_owid_covid') }}
    where is_aggregate = false
)

select
    to_hex(md5(concat(iso_code, '|', cast(report_date as string)))) as epidemic_sk,
    iso_code,
    continent,
    location as country_name,
    report_date,
    total_cases,
    coalesce(new_cases, 0) as new_cases,
    new_cases_smoothed,
    total_deaths,
    coalesce(new_deaths, 0) as new_deaths,
    new_deaths_smoothed,
    total_cases_per_million,
    new_cases_per_million,
    total_deaths_per_million,
    new_deaths_per_million,
    reproduction_rate,
    people_vaccinated,
    people_fully_vaccinated,
    total_vaccinations,
    new_vaccinations,
    stringency_index,
    population,
    vaccination_coverage_1dose,
    vaccination_coverage_full,
    case_fatality_rate,
    case when iso_code = '{{ var("rdc_iso") }}' then true else false end as is_rdc,
    case when continent = 'Africa' then true else false end as is_africa
from base
