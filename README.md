# Observatoire Santé Afrique

**Capstone Big Data & Data Engineering — UPC FASI Master 2026**  
Plateforme Modern Data Stack de bout en bout pour la surveillance épidémiologique en Afrique (focus RDC).

> Dataset : [Our World in Data — COVID-19](https://covid.ourworldindata.org/data/owid-covid-data.csv)  
> **Le jeu NYC TLC Taxi est volontairement exclu** (règle d'examen).

---

## Problématique

Comment industrialiser les données ouvertes OWID pour fournir aux décideurs sanitaires en RDC des **KPIs actualisables** (vagues de cas, mortalité, vaccination) comparés aux pays pairs africains ?

Voir la [fiche de cadrage](docs/fiche-cadrage.md), le [diagramme d'architecture](docs/architecture.md),
le [rapport PDF](docs/rapport-projet-observatoire-sante-afrique.pdf), la
[présentation PPTX](docs/presentation-capstone.pptx) et le
**[runbook Ubuntu PDF](docs/RUNBOOK-UBUNTU.pdf)** ([version Markdown](docs/RUNBOOK-UBUNTU.md)).

---

## Architecture (5+1 couches)

| # | Couche | Techno |
|---|--------|--------|
| 1 | IaC & conteneurs | Terraform + Docker Compose |
| 2 | Ingestion & orchestration | Python batch + **Kestra** |
| 3 | Data Lake Bronze | **GCS** Parquet |
| 4 | Data Warehouse | **BigQuery** (partition + clustering) |
| 5 | Analytics Engineering | **dbt** Star Schema + tests |
| 6 | BI | **Streamlit** (≥ 2 viz : temps + catégorie) |

```
OWID CSV ──► Kestra DAG ──► GCS Parquet (Bronze)
                         ──► BigQuery raw
                         ──► dbt staging / dims / facts
                         ──► Streamlit
```

---

## Prérequis

- Python 3.11+
- Docker Desktop
- Compte **Google Cloud** (projet avec facturation)
- Terraform ≥ 1.5
- `gcloud` CLI (recommandé)
- Make (optionnel ; sinon commandes PowerShell ci-dessous)

---

## Démarrage rapide

> **Ubuntu (dual-boot / Docker)** : suivre le **[runbook PDF](docs/RUNBOOK-UBUNTU.pdf)**
> (installation, déploiement Cloud, Kestra, dbt, Streamlit, checklist de tests).

### 1. Cloner et configurer

```bash
git clone <votre-repo>
cd "Big Data"
python -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

copy .env.example .env
# Éditer .env : GCP_PROJECT_ID, GCS_BUCKET_NAME (unique mondial), chemins credentials
```

Placez votre clé de compte de service dans `credentials/gcp-sa.json`  
(voir [credentials/README.md](credentials/README.md)).

### 2. Provisionner le Cloud (Terraform)

```bash
cd terraform
copy terraform.tfvars.example terraform.tfvars
# Éditer terraform.tfvars
terraform init
terraform apply
cd ..
```

### 3. Orchestrateur local (Kestra)

```bash
docker compose up -d
# UI : http://localhost:8080
# Importer / synchroniser le flow : orchestration/kestra/ingest_owid_daily.yml
```

### 4. Ingestion Bronze → BigQuery

```bash
# Cloud complet
python -m orchestration.ingest_owid

# Dev sans GCP (Parquet local uniquement)
python -m orchestration.ingest_owid --local-only
```

### 5. Transformations dbt

```bash
cd dbt
dbt deps --profiles-dir .
dbt run --profiles-dir .
dbt test --profiles-dir .
dbt docs generate --profiles-dir .
cd ..
```

### 6. Dashboard

```bash
streamlit run dashboard/app.py
```

Avec Make (Git Bash / WSL) :

```bash
make up
make apply
make pipeline
make dashboard
```

---

## Structure du dépôt

```
├── .github/workflows/     # CI structure + syntaxe
├── config/                # settings.yaml (cadrage machine-readable)
├── credentials/           # gcp-sa.json (local, gitignoré)
├── dashboard/             # Streamlit
├── data/                  # raw + processed (local cache)
├── dbt/                   # projet dbt (staging + marts)
├── docs/                  # cadrage, architecture
├── orchestration/         # ingest Python + flows Kestra
├── terraform/             # GCS + BigQuery
├── .env.example
├── docker-compose.yml
├── Makefile
└── README.md
```

---

## Modèle dimensionnel (dbt)

- `stg_owid_covid` — Silver, typage, flag agrégats `OWID_*`
- `dim_country` — pays, population, HDI, flag RDC
- `dim_date` — calendrier
- `fact_epidemic_daily` — grain pays×jour, **partition `report_date`**, **cluster `continent, iso_code`**
- `mart_africa_kpis` — snapshots + tendances mensuelles Afrique

Tests : `unique`, `not_null`, `relationships`, test custom présence RDC (`COD`).

---

## Dashboard — insights attendus

1. **Chronologique** : courbes des nouveaux cas par pays (détection de vagues).  
2. **Catégoriel** : couverture vaccinale et décès / million entre pays sélectionnés.  
3. Filtres interactifs : pays + période.

---

## Sécurité & reproductibilité

- Aucun secret dans Git (`.env`, JSON SA exclus).
- Test à blanc : `git clone` → suivre ce README → `terraform apply` → ingest → dbt → Streamlit.
- CI GitHub Actions vérifie l'arborescence et la syntaxe Python.

---

## Capsule vidéo (screencast 5–7 min) — plan recommandé

1. Problématique + architecture (1 min)  
2. `terraform apply` + bucket/datasets (1 min)  
3. Lancement Kestra / exécution ingestion (1–2 min)  
4. `dbt run` + `dbt test` + lineage (1–2 min)  
5. Navigation dashboard + insights RDC (1–2 min)

---

## Barème couvert

| Critère | Couverture projet |
|---------|-------------------|
| Problématique & dataset | Santé / Afrique / OWID |
| Cloud & IaC | Terraform GCS + BQ |
| Ingestion & orchestration | Python + Kestra DAG |
| DWH & optimisation | Partition + clustering |
| dbt & qualité | Star schema + tests |
| Dashboard BI | Streamlit 2+ viz |
| Reproductibilité | README + .env.example + CI |
| Bonus | Makefile + GitHub Actions |

---

## Auteurs

Groupe Master Big Data Analytics — Université Protestante au Congo (UPC)  
Titulaire du cours : Professeur Mukenze N.J.
