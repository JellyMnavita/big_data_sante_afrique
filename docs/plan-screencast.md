# Plan capsule vidéo (5–7 minutes)

## Minute 0:00–1:00 — Contexte
- Présenter la problématique santé / RDC
- Montrer que le dataset n’est **pas** NYC Taxi (OWID COVID)
- Afficher le schéma d’architecture (`docs/architecture.md`)

## Minute 1:00–2:00 — Infrastructure as Code
- Montrer `terraform/*.tf`
- Lancer `terraform plan` / extrait de `terraform apply`
- Montrer bucket GCS + datasets BigQuery dans la console GCP

## Minute 2:00–3:30 — Ingestion & orchestration
- Ouvrir Kestra (`localhost:8080`) ou exécuter `python -m orchestration.ingest_owid`
- Montrer le Parquet Bronze / table `owid_covid_raw`
- Souligner idempotence (`WRITE_TRUNCATE` + `latest/`)

## Minute 3:30–5:00 — dbt
- `dbt run` + `dbt test`
- Montrer Star Schema : `dim_country`, `dim_date`, `fact_epidemic_daily`
- Capturer le lineage (`dbt docs`)

## Minute 5:00–6:30 — Dashboard
- Lancer Streamlit
- Viz temporelle (nouveaux cas) + catégorielle (vaccination / mortalité)
- Insight RDC vs pays pairs

## Minute 6:30–7:00 — Reproductibilité
- README, `.env.example`, absence de secrets
- Mention CI GitHub Actions + Makefile
