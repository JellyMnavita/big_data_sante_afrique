{{
  config(
    materialized='view',
    tags=['staging', 'silver']
  )
}}

/*
  Silver — nettoyage / typage de la table Bronze BigQuery.
  Source: {project}.sante_afrique_raw.owid_covid_raw
*/

with source as (
    select *
    from {{ source('raw', 'owid_covid_raw') }}
),

typed as (
    select
        cast(iso_code as string) as iso_code,
        cast(continent as string) as continent,
        cast(location as string) as location,
        cast(date as date) as report_date,
        cast(total_cases as float64) as total_cases,
        cast(new_cases as float64) as new_cases,
        cast(new_cases_smoothed as float64) as new_cases_smoothed,
        cast(total_deaths as float64) as total_deaths,
        cast(new_deaths as float64) as new_deaths,
        cast(new_deaths_smoothed as float64) as new_deaths_smoothed,
        cast(total_cases_per_million as float64) as total_cases_per_million,
        cast(new_cases_per_million as float64) as new_cases_per_million,
        cast(total_deaths_per_million as float64) as total_deaths_per_million,
        cast(new_deaths_per_million as float64) as new_deaths_per_million,
        cast(reproduction_rate as float64) as reproduction_rate,
        cast(people_vaccinated as float64) as people_vaccinated,
        cast(people_fully_vaccinated as float64) as people_fully_vaccinated,
        cast(total_vaccinations as float64) as total_vaccinations,
        cast(new_vaccinations as float64) as new_vaccinations,
        cast(stringency_index as float64) as stringency_index,
        cast(population as float64) as population,
        cast(population_density as float64) as population_density,
        cast(median_age as float64) as median_age,
        cast(gdp_per_capita as float64) as gdp_per_capita,
        cast(life_expectancy as float64) as life_expectancy,
        cast(human_development_index as float64) as human_development_index,
        cast(ingestion_ts as timestamp) as ingestion_ts,
        -- agrégats OWID (World, continents) vs pays
        case
            when iso_code like 'OWID_%' then true
            else false
        end as is_aggregate
    from source
    where date is not null
      and location is not null
)

select * from typed
