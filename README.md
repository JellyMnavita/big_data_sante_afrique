# Télécom Afrique

**Capstone Big Data & Data Engineering — UPC FASI Master 2026**  
**Domaine groupe : TÉLÉCOM** · Plateforme Modern Data Stack — pénétration mobile, Internet & marché (focus RDC).

## Groupe

| Matricule | Nom | Postnom | Prénom |
|-----------|-----|---------|--------|
| SI023922 | ISAMBO | ELIKA | LOUIS |
| SI013522 | LUKALI | BUKASA | DANIEL |
| SI004022 | MAWEJA | NAVITA | JELLY |

> Dataset : indicateurs ICT Banque mondiale (+ KPIs marché) — **hors NYC Taxi**.

---

## Problématique

Comment industrialiser les indicateurs télécom (mobile, Internet, marché) pour fournir aux décideurs en RDC des **KPIs actualisables**, comparés aux pays pairs africains ?

Voir la [fiche de cadrage](docs/fiche-cadrage.md), le [diagramme d'architecture](docs/architecture.md),
le [rapport PDF](docs/rapport-projet-telecom-afrique.pdf), la
[présentation PPTX](docs/presentation-capstone.pptx) et le
**[runbook Ubuntu PDF](docs/RUNBOOK-UBUNTU.pdf)** ([Markdown](docs/RUNBOOK-UBUNTU.md)).

---

## Architecture (6 couches)

| # | Couche | Techno |
|---|--------|--------|
| 1 | IaC & conteneurs | Terraform + Docker Compose |
| 2 | Ingestion & orchestration | Python batch + **Kestra** |
| 3 | Data Lake Bronze | **GCS** Parquet |
| 4 | Data Warehouse | **BigQuery** (partition + clustering) |
| 5 | Analytics Engineering | **dbt** Star Schema + tests |
| 6 | BI | **Streamlit** (≥ 2 viz : temps + catégorie) |

```
World Bank ICT ──► Kestra DAG ──► GCS Parquet (Bronze)
                               ──► BigQuery raw
                               ──► dbt staging / dims / facts
                               ──► Streamlit
```

---

## Prérequis

- Python 3.11+ · Docker · Compte **GCP** · Terraform ≥ 1.5 · `gcloud` (recommandé)

---

## Démarrage rapide

> **Ubuntu (dual-boot / Docker)** : [`docs/RUNBOOK-UBUNTU.pdf`](docs/RUNBOOK-UBUNTU.pdf)

```bash
git clone https://github.com/JellyMnavita/big_data_sant-_afrique.git
cd big_data_sant-_afrique
python3 -m venv .venv && source .venv/bin/activate   # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env   # renseigner GCP_* + credentials/gcp-sa.json

cd terraform && cp terraform.tfvars.example terraform.tfvars
# éditer terraform.tfvars puis :
terraform init && terraform apply && cd ..

docker compose up -d
python -m orchestration.ingest_telecom
cd dbt && dbt deps --profiles-dir . && dbt run --profiles-dir . && dbt test --profiles-dir . && cd ..
streamlit run dashboard/app.py
```

Démo sans Cloud :

```bash
python -m orchestration.ingest_telecom --local-only
streamlit run dashboard/app.py
```

Make : `make up` · `make apply` · `make pipeline` · `make dashboard`

---

## Modèle dimensionnel (dbt)

- `stg_telecom_indicators` — Silver, typage
- `dim_country` — pays, région, flag RDC
- `dim_date` — calendrier
- `fact_telecom_monthly` — grain pays×mois, **partition `report_date`**, **cluster `region, iso_code`**
- `mart_telecom_kpis` — snapshots + tendances

Tests : `unique`, `not_null`, `relationships`, présence RDC (`COD`).

---

## Dashboard

1. **Chronologique** : abonnements mobiles / 100 hab.  
2. **Catégoriel** : Internet % + ARPU / broadband  
3. Filtres région / pays / période + membres du groupe

---

## Barème couvert

| Critère | Couverture |
|---------|------------|
| Problématique & dataset | Télécom / Afrique / World Bank ICT |
| Cloud & IaC | Terraform GCS + BigQuery |
| Ingestion & orchestration | Python + Kestra DAG |
| DWH & optimisation | Partition + clustering |
| dbt & qualité | Star schema + tests |
| Dashboard BI | Streamlit ≥ 2 viz |
| Reproductibilité | README + runbook + CI |
| Bonus | Makefile + GitHub Actions |

---

## Auteurs

Groupe **TÉLÉCOM** — Master Big Data Analytics, UPC  
Titulaire : Professeur Mukenze N.J.
