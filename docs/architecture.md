# Architecture — Observatoire Santé Afrique

## Diagramme logique (Modern Data Stack)

```mermaid
flowchart LR
  subgraph SRC["Source"]
    OWID["OWID COVID CSV"]
  end

  subgraph C1["Couche 1 — IaC & Conteneurs"]
    TF["Terraform"]
    DC["docker-compose / Kestra"]
  end

  subgraph C2["Couche 2 — Ingestion"]
    PY["ingest_owid.py"]
    DAG["Kestra DAG"]
  end

  subgraph C3["Couche 3 — Data Lake"]
    GCS["GCS Bronze Parquet"]
  end

  subgraph C4["Couche 4 — DWH"]
    BQR["BigQuery raw\npartition date\ncluster continent,iso"]
    BQA["BigQuery analytics"]
  end

  subgraph C5["Couche 5 — dbt"]
    STG["stg_owid_covid"]
    DIM["dim_country / dim_date"]
    FACT["fact_epidemic_daily"]
    MART["mart_africa_kpis"]
  end

  subgraph C6["Couche 6 — BI"]
    ST["Streamlit Dashboard"]
  end

  OWID --> DAG --> PY
  TF --> GCS
  TF --> BQR
  TF --> BQA
  DC --> DAG
  PY --> GCS --> BQR
  BQR --> STG --> DIM
  STG --> FACT --> MART
  FACT --> ST
  MART --> ST
```

## Medallion

| Couche | Stockage | Contenu |
|--------|----------|---------|
| Bronze | `gs://…/bronze/owid_covid/` | Parquet brut + `latest/` |
| Silver | BigQuery `…_staging.stg_owid_covid` | Typage, flag agrégats |
| Gold | BigQuery `…_marts.*` | Star Schema + KPIs Afrique |

## Optimisations BigQuery

- **Partitionnement** : `DAY` sur `date` / `report_date` → prune les scans temporels  
- **Clustering** : `continent`, `iso_code` → accélère filtres Afrique / RDC  
- **Justification** : les dashboards filtrent presque toujours une fenêtre de dates + un sous-ensemble de pays africains

## Star Schema

```
dim_date (date_sk)
    ↑
fact_epidemic_daily (epidemic_sk, iso_code, report_date, measures…)
    ↑
dim_country (country_sk = iso_code)
```

## Sécurité

- Secrets uniquement dans `.env` + `credentials/gcp-sa.json` (gitignorés)  
- `.env.example` documente les clés sans valeurs sensibles  
- Compte de service GCP avec rôles minimaux : Storage Object Admin, BigQuery Data Editor, Job User
