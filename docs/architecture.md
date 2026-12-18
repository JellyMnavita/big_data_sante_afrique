# Architecture — Télécom Afrique

## Diagramme logique

```mermaid
flowchart LR
  SRC["World Bank ICT / marché"] --> DAG["Kestra DAG"]
  DAG --> PY["ingest_telecom.py"]
  TF["Terraform"] --> GCS["GCS Bronze Parquet"]
  TF --> BQR["BigQuery raw"]
  TF --> BQA["BigQuery analytics"]
  DC["docker-compose"] --> DAG
  PY --> GCS --> BQR
  BQR --> STG["stg_telecom_indicators"]
  STG --> DIM["dim_country / dim_date"]
  STG --> FACT["fact_telecom_monthly"]
  FACT --> MART["mart_telecom_kpis"]
  FACT --> ST["Streamlit Dashboard"]
  MART --> ST
```

## Medallion

| Couche | Stockage | Contenu |
|--------|----------|---------|
| Bronze | `gs://…/bronze/telecom/` | Parquet brut + `latest/` |
| Silver | `…_staging.stg_telecom_indicators` | Typage |
| Gold | `…_marts.*` | Star Schema + KPIs |

## Optimisations BigQuery

- **Partition** : `report_date` (DAY/MONTH)  
- **Clustering** : `region`, `iso_code`  
- **Pourquoi** : filtres dashboard = période + sous-région / pays Afrique / RDC

## Star Schema

```
dim_date ← fact_telecom_monthly → dim_country
```

## Groupe TELECOM

ISAMBO Elika Louis · LUKALI Bukasa Daniel · MAWEJA Navita Jelly
