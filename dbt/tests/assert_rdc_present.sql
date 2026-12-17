-- La RDC (COD) doit être présente dans la dimension pays
select 1 as fail
where not exists (
    select 1
    from {{ ref('dim_country') }}
    where iso_code = 'COD'
)
