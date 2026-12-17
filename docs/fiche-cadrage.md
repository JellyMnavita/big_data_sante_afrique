# Fiche de cadrage — Observatoire Santé Afrique

**Projet** : Capstone Big Data & Data Engineering — UPC FASI Master 2026  
**Domaine** : Santé publique (cas d'usage stratégique RDC / Afrique)  
**Dataset** : Our World in Data — COVID-19 (`owid-covid-data.csv`) — **hors NYC Taxi**

---

## 1. Problématique métier

Les autorités sanitaires et les partenaires humanitaires en RDC ont besoin d'une **vue décisionnelle actualisable** sur la dynamique épidémique en Afrique : détection des vagues, comparaison avec les pays pairs, suivi de la couverture vaccinale et de la létalité.

Les données existent en open data, mais elles ne sont pas industrialisées (pas de Data Lake, pas de tests qualité, pas de Star Schema, pas de dashboard reproductible).

**Question centrale**  
> Comment construire une plateforme Modern Data Stack qui transforme le flux OWID en indicateurs actionnables pour la RDC et l'Afrique centrale ?

---

## 2. KPIs cibles

| ID | KPI | Type | Usage |
|----|-----|------|-------|
| KPI-1 | Nouveaux cas / jour (lissé) | Temporel | Alerte vagues |
| KPI-2 | Décès cumulés & pour 1M hab. | Catégoriel | Priorisation pays |
| KPI-3 | Couverture vaccinale (≥1 dose / complète) | Catégoriel | Campagnes |
| KPI-4 | Taux de létalité (CFR) | Catégoriel | Gravité |
| KPI-5 | RDC vs pairs (Rwanda, Ouganda, Kenya, RSA) | Comparatif | Benchmarking |

---

## 3. Jeu de données

- **Source** : https://covid.ourworldindata.org/data/owid-covid-data.csv  
- **Licence** : CC BY 4.0 (Our World in Data)  
- **Volume** : > 200 000 lignes, ~60+ colonnes, historique multi-années  
- **Grain** : pays × jour  
- **Dimension temporelle** : `date`  
- **Catégories** : `continent`, `location`, `iso_code`  
- **Mesures** : cas, décès, vaccinations, population, HDI, etc.

---

## 4. Architecture (résumé)

```
OWID CSV → Kestra DAG → Parquet GCS (Bronze)
                      → BigQuery raw (partition + cluster)
                      → dbt (Silver staging → Gold star schema)
                      → Streamlit / Looker Studio
```

Détail : voir [architecture.md](./architecture.md).

---

## 5. Stack technique

| Couche | Techno |
|--------|--------|
| IaC | Terraform (GCS + BigQuery) |
| Conteneurs | Docker Compose (Kestra + Postgres) |
| Ingestion | Python (pandas + pyarrow + GCP SDK) |
| Orchestration | Kestra (DAG déclaratif) |
| Lake | GCS Parquet |
| Warehouse | BigQuery |
| Transform | dbt-bigquery |
| BI | Streamlit (+ compatible Looker Studio) |

---

## 6. Périmètre & hors-périmètre

**In scope** : batch quotidien, Afrique focus, Star Schema, tests dbt, dashboard ≥2 viz.  
**Out of scope** : streaming Kafka, modèles prédictifs avancés (bonus BQML possible), données cliniques nominatives.
