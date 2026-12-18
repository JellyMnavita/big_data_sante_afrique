# Plan capsule vidéo (5–7 min) — Télécom Afrique

## 0:00–1:00 — Contexte
- Domaine **TÉLÉCOM**, groupe (ISAMBO, LUKALI, MAWEJA)
- Problématique RDC / pénétration mobile & Internet
- Dataset ≠ NYC Taxi (Banque mondiale ICT)

## 1:00–2:00 — IaC
- `terraform/*.tf` → GCS + BigQuery `telecom_*`
- Partition `report_date` + clustering `region, iso_code`

## 2:00–3:30 — Ingestion
- Kestra ou `python -m orchestration.ingest_telecom`
- Bronze `gs://…/bronze/telecom/` + table `telecom_indicators_raw`

## 3:30–5:00 — dbt
- `dbt run` + `dbt test`
- `dim_country`, `dim_date`, `fact_telecom_monthly`

## 5:00–6:30 — Dashboard
- Streamlit : courbe mobile + barres Internet/ARPU + membres groupe

## 6:30–7:00 — Reproductibilité
- README, runbook PDF, `.env.example`, zéro secret
