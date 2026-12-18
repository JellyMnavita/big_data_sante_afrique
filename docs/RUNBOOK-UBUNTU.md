# Runbook Ubuntu — Télécom Afrique

> **PDF designé :** [`RUNBOOK-UBUNTU.pdf`](./RUNBOOK-UBUNTU.pdf)

Guide pour **lancer**, **déployer** et **valider** le projet depuis **Ubuntu** (Docker en dual-boot).

**Groupe TÉLÉCOM** : ISAMBO Elika Louis · LUKALI Bukasa Daniel · MAWEJA Navita Jelly  
**Repo** : https://github.com/JellyMnavita/big_data_sant-_afrique

---

## 0. Dual-boot

Préférer un clone sur le disque Linux (`~/projets/`, ext4) plutôt que `/mnt/c` (NTFS) pour Docker.

```bash
cd ~ && mkdir -p ~/projets && cd ~/projets
git clone https://github.com/JellyMnavita/big_data_sant-_afrique.git
cd big_data_sant-_afrique
```

---

## 1. Prérequis

```bash
docker --version && docker compose version
sudo systemctl start docker
sudo usermod -aG docker $USER   # puis re-login
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git make curl unzip terraform
```

Compte GCP + clé SA → `credentials/gcp-sa.json` (rôles Storage Object Admin, BigQuery Data Editor, Job User).

---

## 2. Configuration

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env && nano .env
```

Variables clés : `GCP_PROJECT_ID`, `GCS_BUCKET_NAME` (unique), `BQ_DATASET_RAW=telecom_afrique_raw`, `BQ_DATASET_ANALYTICS=telecom_afrique_analytics`.

```bash
set -a && source .env && set +a
export GOOGLE_APPLICATION_CREDENTIALS="$(pwd)/credentials/gcp-sa.json"
```

---

## 3. Déploiement (ordre strict)

### A — Terraform
```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars   # éditer
terraform init && terraform plan && terraform apply
cd ..
gsutil ls "gs://${GCS_BUCKET_NAME}/bronze/telecom/"
```

### B — Kestra
```bash
docker compose up -d
# UI http://localhost:8080 — flow: orchestration/kestra/ingest_telecom_daily.yml
```

### C — Ingestion
```bash
python -m orchestration.ingest_telecom
# ou: python -m orchestration.ingest_telecom --local-only
```

### D — dbt
```bash
cd dbt
dbt deps --profiles-dir . && dbt debug --profiles-dir .
dbt run --profiles-dir . && dbt test --profiles-dir .
cd ..
```

### E — Dashboard
```bash
streamlit run dashboard/app.py
# http://localhost:8501
```

Make : `make up` · `make apply` · `make ingest` · `make dbt-run` · `make dashboard`

---

## 4. Checklist de tests

- [ ] Pas de secrets dans Git (`.env`, `gcp-sa.json`)
- [ ] Dataset ≠ NYC Taxi (Télécom / World Bank)
- [ ] `docker compose ps` → kestra Up
- [ ] Terraform → bucket + datasets `telecom_afrique_*`
- [ ] Table raw : partition `report_date`, cluster `region,iso_code`
- [ ] Ingest OK + Parquet `bronze/telecom/`
- [ ] `dbt test` vert (dims/faits + RDC COD)
- [ ] Streamlit : viz temporelle + catégorielle + membres groupe
- [ ] Test clone vierge reproductible

```bash
bq query --use_legacy_sql=false \
  "SELECT COUNT(*) n FROM \`${GCP_PROJECT_ID}.${BQ_DATASET_RAW}.telecom_indicators_raw\`"
```

---

## 5. Dépannage

| Problème | Solution |
|----------|----------|
| Docker permission | `usermod -aG docker` + re-login |
| Bucket name exists | Changer `GCS_BUCKET_NAME` |
| Compose lent sur /mnt/c | Recloner dans `~/projets` |
| Streamlit vide | `python -m orchestration.ingest_telecom --local-only` |
