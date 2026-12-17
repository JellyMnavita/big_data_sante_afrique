# Runbook Ubuntu — Observatoire Santé Afrique

> **Version designée PDF :** [`RUNBOOK-UBUNTU.pdf`](./RUNBOOK-UBUNTU.pdf)

Guide opérationnel pour **lancer**, **déployer** et **valider** le projet depuis **Ubuntu** (dual-boot).  
Docker tourne sur Ubuntu ; ce runbook est la procédure de référence pour la soutenance et le test à blanc.

> Repo : https://github.com/JellyMnavita/big_data_sant-_afrique

---

## 0. Contexte dual-boot (Windows ↔ Ubuntu)

| Situation | Que faire |
|-----------|-----------|
| Docker uniquement sur Ubuntu | Faire **tout le déploiement Docker / Kestra** sous Ubuntu |
| Projet déjà cloné sous Windows | Soit recloner sous Ubuntu (recommandé), soit monter la partition NTFS |
| Credentials GCP | Les créer une fois ; copier `gcp-sa.json` dans `credentials/` sous Ubuntu |
| Données locales (`data/processed`) | Non versionnées — à régénérer avec l’ingestion |

### Option A — Reclone propre (recommandé)

```bash
cd ~
mkdir -p ~/projets && cd ~/projets
git clone https://github.com/JellyMnavita/big_data_sant-_afrique.git
cd big_data_sant-_afrique
```

### Option B — Accéder au dossier Windows depuis Ubuntu

```bash
# Exemple : partition Windows souvent montée sous /mnt/c ou /media/...
ls /mnt/c/Users/Jelly/3D\ Objects/programmation/Python\ Project/Big\ Data
cd "/mnt/c/Users/Jelly/3D Objects/programmation/Python Project/Big Data"
```

> Sous NTFS, Docker volume mounts peuvent être lents ou capricieux.  
> **Préférez un clone dans `~/projets/` (ext4)** pour Kestra/Docker.

---

## 1. Prérequis Ubuntu

### 1.1 Vérifier Docker

```bash
docker --version
docker compose version
sudo systemctl status docker
# Si inactif :
sudo systemctl start docker
sudo usermod -aG docker $USER   # puis se déconnecter / reconnecter
docker run --rm hello-world
```

### 1.2 Installer les outils

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git make curl unzip

# Terraform (HashiCorp)
curl -fsSL https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | \
  sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt update && sudo apt install -y terraform

# gcloud CLI (recommandé)
# https://cloud.google.com/sdk/docs/install#deb
```

### 1.3 Compte Google Cloud (une seule fois)

1. Créer un projet GCP avec facturation activée  
2. Créer un compte de service + rôles :
   - `roles/storage.objectAdmin`
   - `roles/bigquery.dataEditor`
   - `roles/bigquery.jobUser`
3. Télécharger la clé JSON → la placer ici :

```bash
mkdir -p credentials
# Copier votre fichier téléchargé :
cp ~/Téléchargements/votre-cle.json credentials/gcp-sa.json
chmod 600 credentials/gcp-sa.json
```

Voir aussi `credentials/README.md`.

---

## 2. Configuration locale

```bash
cd ~/projets/big_data_sant-_afrique   # ou votre chemin

python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt

cp .env.example .env
nano .env   # ou code .env
```

### Variables `.env` à renseigner obligatoirement

```bash
GCP_PROJECT_ID=mon-projet-gcp
GCP_REGION=europe-west1
GCP_LOCATION=EU
GCS_BUCKET_NAME=upc-sante-afrique-datalake-VOTRENOM   # doit être unique mondialement
BQ_DATASET_RAW=sante_afrique_raw
BQ_DATASET_ANALYTICS=sante_afrique_analytics
GOOGLE_APPLICATION_CREDENTIALS=./credentials/gcp-sa.json
```

Charger les variables dans le shell courant :

```bash
set -a && source .env && set +a
export GOOGLE_APPLICATION_CREDENTIALS="$(pwd)/credentials/gcp-sa.json"
```

Auth applicative GCP :

```bash
gcloud auth activate-service-account --key-file="$GOOGLE_APPLICATION_CREDENTIALS"
gcloud config set project "$GCP_PROJECT_ID"
```

---

## 3. Déploiement — étapes dans l’ordre

Suivre **dans cet ordre**. Ne pas sauter l’étape Terraform si vous voulez le Cloud complet.

### Étape A — Infrastructure Cloud (Terraform)

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
nano terraform.tfvars
```

Exemple `terraform.tfvars` :

```hcl
project_id        = "mon-projet-gcp"
region            = "europe-west1"
location          = "EU"
bucket_name       = "upc-sante-afrique-datalake-VOTRENOM"
dataset_raw       = "sante_afrique_raw"
dataset_analytics = "sante_afrique_analytics"
```

```bash
terraform init
terraform plan
terraform apply
# taper yes
cd ..
```

**Attendu** : outputs `datalake_bucket`, `bq_dataset_raw`, `bq_raw_table`.

Vérification console :

```bash
gsutil ls "gs://${GCS_BUCKET_NAME}/"
bq ls --project_id="$GCP_PROJECT_ID"
```

---

### Étape B — Orchestrateur Docker (Kestra)

```bash
# Depuis la racine du repo
docker compose up -d
docker compose ps
docker compose logs -f kestra   # Ctrl+C pour quitter les logs
```

- UI Kestra : http://localhost:8080  
- Flow fourni : `orchestration/kestra/ingest_owid_daily.yml`

Si le flow n’apparaît pas automatiquement, créez-le dans l’UI (namespace `upc.sante.afrique`) en collant le YAML, ou synchronisez via l’UI « Flows ».

**Arrêt** :

```bash
docker compose down
```

---

### Étape C — Ingestion Bronze → GCS → BigQuery

```bash
source .venv/bin/activate
set -a && source .env && set +a
export GOOGLE_APPLICATION_CREDENTIALS="$(pwd)/credentials/gcp-sa.json"

# Pipeline Cloud complet
python -m orchestration.ingest_owid
```

**Attendu dans les logs** :

- téléchargement OWID (centaines de milliers de lignes)
- Parquet local écrit
- Upload `gs://…/bronze/owid_covid/…`
- Load BigQuery `…sante_afrique_raw.owid_covid_raw` OK

**Mode démo sans Cloud** (si GCP pas prêt) :

```bash
python -m orchestration.ingest_owid --local-only
```

---

### Étape D — Transformations dbt (Silver / Gold)

```bash
source .venv/bin/activate
set -a && source .env && set +a
export GOOGLE_APPLICATION_CREDENTIALS="$(pwd)/credentials/gcp-sa.json"

cd dbt
dbt deps --profiles-dir .
dbt debug --profiles-dir .    # doit être "All checks passed!"
dbt run --profiles-dir .
dbt test --profiles-dir .
dbt docs generate --profiles-dir .
# Optionnel : dbt docs serve --profiles-dir . --port 8081
cd ..
```

**Attendu** : modèles `stg_owid_covid`, `dim_country`, `dim_date`, `fact_epidemic_daily`, `mart_africa_kpis` créés ; tests verts (y compris présence RDC / COD).

---

### Étape E — Dashboard BI

```bash
source .venv/bin/activate
set -a && source .env && set +a
export GOOGLE_APPLICATION_CREDENTIALS="$(pwd)/credentials/gcp-sa.json"

streamlit run dashboard/app.py
```

- URL locale : http://localhost:8501  
- Vérifier **2 visualisations** : courbe temporelle + barres catégorielles  
- Filtres pays / période + focus RDC

---

### Raccourcis Make (si Make installé)

```bash
make up          # docker compose up -d
make apply       # terraform apply (nécessite .env chargé)
make ingest      # ingestion Cloud
make dbt-run
make dbt-test
make dashboard
make pipeline    # ingest + dbt-run + dbt-test
```

---

## 4. Plan de tests — « est-ce qu’on a tout bien fait ? »

Cocher chaque case. Tout doit être **vert** avant la vidéo / la soumission.

### 4.1 Tests structure & sécurité

| # | Test | Commande / action | OK ? |
|---|------|-------------------|------|
| S1 | Repo clonable | `git clone …` depuis une machine vierge | ☐ |
| S2 | Pas de secrets dans Git | Aucun `.env` / `gcp-sa.json` sur GitHub | ☐ |
| S3 | `.env.example` présent | `ls .env.example` | ☐ |
| S4 | Arborescence examen | `terraform/`, `dbt/`, `orchestration/`, `dashboard/`, `docker-compose.yml` | ☐ |
| S5 | Dataset ≠ NYC Taxi | README + source OWID | ☐ |

```bash
# Contrôle rapide secrets
git ls-files | grep -E '\.env$|gcp-sa\.json' && echo "ERREUR: secret versionné" || echo "OK secrets"
```

### 4.2 Tests infrastructure

| # | Test | Commande / action | OK ? |
|---|------|-------------------|------|
| I1 | Docker healthy | `docker compose ps` → kestra + postgres Up | ☐ |
| I2 | Kestra UI | http://localhost:8080 s’ouvre | ☐ |
| I3 | Terraform apply | bucket + 2 datasets BQ créés | ☐ |
| I4 | Partition + clustering | table raw : partition `date`, cluster `continent,iso_code` | ☐ |

```bash
# Vérifier table BigQuery
bq show --format=prettyjson "${GCP_PROJECT_ID}:${BQ_DATASET_RAW}.owid_covid_raw" | \
  grep -E 'timePartitioning|clustering|field'
```

### 4.3 Tests ingestion

| # | Test | Attendu | OK ? |
|---|------|---------|------|
| N1 | Ingest Cloud | logs sans erreur, fin « Pipeline d'ingestion terminé » | ☐ |
| N2 | Parquet Bronze GCS | `gsutil ls gs://$GCS_BUCKET_NAME/bronze/owid_covid/` | ☐ |
| N3 | Lignes BQ | `SELECT COUNT(*) FROM …owid_covid_raw` ≫ 1000 | ☐ |
| N4 | Idempotence | relancer ingest → pas de doublons (TRUNCATE) | ☐ |

```bash
bq query --use_legacy_sql=false \
  "SELECT COUNT(*) AS n, COUNT(DISTINCT continent) AS continents
   FROM \`${GCP_PROJECT_ID}.${BQ_DATASET_RAW}.owid_covid_raw\`"
```

### 4.4 Tests dbt & qualité

| # | Test | Attendu | OK ? |
|---|------|---------|------|
| D1 | `dbt debug` | All checks passed | ☐ |
| D2 | `dbt run` | 5 modèles OK | ☐ |
| D3 | `dbt test` | 0 failing (unique, not_null, relationships, RDC) | ☐ |
| D4 | Star Schema | `dim_country`, `dim_date`, `fact_epidemic_daily` existent | ☐ |
| D5 | Fact optimisée | partition `report_date` + cluster continent/iso | ☐ |

```bash
bq query --use_legacy_sql=false \
  "SELECT COUNT(*) AS n_rdc
   FROM \`${GCP_PROJECT_ID}.${BQ_DATASET_ANALYTICS}_marts.dim_country\`
   WHERE iso_code = 'COD'"
# Attendu : n_rdc = 1
```

### 4.5 Tests dashboard

| # | Test | Attendu | OK ? |
|---|------|---------|------|
| B1 | Streamlit démarre | http://localhost:8501 | ☐ |
| B2 | Source Gold / local | sidebar affiche BigQuery ou Parquet | ☐ |
| B3 | Viz temporelle | courbe nouveaux cas | ☐ |
| B4 | Viz catégorielle | barres vaccination / mortalité | ☐ |
| B5 | Filtres | pays + période fonctionnels | ☐ |
| B6 | Insight RDC | RDC sélectionnable / mentionnée | ☐ |

### 4.6 Test à blanc « clone vierge » (jalon examen)

Sur Ubuntu, dans un dossier **neuf** :

```bash
cd /tmp
rm -rf big_data_sant-_afrique
git clone https://github.com/JellyMnavita/big_data_sant-_afrique.git
cd big_data_sant-_afrique

# Recopier UNIQUEMENT vos secrets locaux (jamais commités)
cp /chemin/vers/.env .env
mkdir -p credentials && cp /chemin/vers/gcp-sa.json credentials/gcp-sa.json

python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
set -a && source .env && set +a
export GOOGLE_APPLICATION_CREDENTIALS="$(pwd)/credentials/gcp-sa.json"

cd terraform && terraform init && terraform apply -auto-approve && cd ..
docker compose up -d
python -m orchestration.ingest_owid
cd dbt && dbt deps --profiles-dir . && dbt run --profiles-dir . && dbt test --profiles-dir . && cd ..
streamlit run dashboard/app.py
```

Si ce scénario passe → **reproductibilité = OK** (critère 7 du barème).

---

## 5. Ordre de démo pour la vidéo (5–7 min)

1. Montrer le repo GitHub + architecture (`docs/architecture.md`)  
2. `terraform apply` / console GCP (bucket + BQ)  
3. `docker compose ps` + UI Kestra  
4. Relancer ou montrer logs d’ingestion  
5. `dbt test` + lineage docs  
6. Naviguer Streamlit (2 viz + filtre RDC)  
7. Rappeler `.env.example` et absence de secrets  

Détail : `docs/plan-screencast.md`.

---

## 6. Dépannage rapide Ubuntu

| Problème | Solution |
|----------|----------|
| `permission denied` Docker | `sudo usermod -aG docker $USER` puis re-login |
| Port 8080 déjà pris | `sudo lsof -i :8080` ou changer le mapping dans `docker-compose.yml` |
| `getaddrinfo failed` / réseau | vérifier DNS ; le script a des miroirs OWID + fallback |
| `dbt debug` échoue | chemin absolu vers `gcp-sa.json` + `GCP_PROJECT_ID` correct |
| Bucket name already exists | changer `GCS_BUCKET_NAME` (doit être unique au monde) |
| Streamlit sans données | lancer d’abord ingest (`--local-only` au minimum) |
| Compose lent sur `/mnt/c` | recloner le repo sur le disque Linux (`~/projets`) |

---

## 7. Checklist finale soumission

- [ ] Repo GitHub public à jour  
- [ ] README + ce runbook + rapport PDF + PPTX  
- [ ] Terraform + Docker + ingest + dbt + Streamlit validés sur Ubuntu  
- [ ] Tests §4 tous cochés  
- [ ] Capsule vidéo 5–7 min enregistrée  
- [ ] Peer review (jour 14) prévu  

---

*Observatoire Santé Afrique — Capstone UPC FASI Master Big Data Analytics 2026*
