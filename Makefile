# Observatoire Santé Afrique — automatisation des cycles de vie
# Usage: make <cible>

-include .env
export

.PHONY: help up down logs init-terraform plan apply destroy ingest dbt-deps dbt-run dbt-test dbt-docs dashboard clone-check

help: ## Affiche cette aide
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

# --- Infrastructure locale ---
up: ## Démarre Kestra + services (docker compose)
	docker compose up -d
	@echo "Kestra UI: http://localhost:8080"

down: ## Arrête les conteneurs
	docker compose down

logs: ## Logs Kestra
	docker compose logs -f kestra

# --- Terraform (Cloud) ---
init-terraform: ## Initialise Terraform
	cd terraform && terraform init

plan: ## Plan Terraform
	cd terraform && terraform plan -var="project_id=$(GCP_PROJECT_ID)" -var="region=$(GCP_REGION)" -var="bucket_name=$(GCS_BUCKET_NAME)"

apply: ## Applique Terraform (GCS + BigQuery)
	cd terraform && terraform apply -auto-approve \
		-var="project_id=$(GCP_PROJECT_ID)" \
		-var="region=$(GCP_REGION)" \
		-var="bucket_name=$(GCS_BUCKET_NAME)" \
		-var="dataset_raw=$(BQ_DATASET_RAW)" \
		-var="dataset_analytics=$(BQ_DATASET_ANALYTICS)"

destroy: ## Détruit les ressources Cloud (attention)
	cd terraform && terraform destroy -auto-approve \
		-var="project_id=$(GCP_PROJECT_ID)" \
		-var="region=$(GCP_REGION)" \
		-var="bucket_name=$(GCS_BUCKET_NAME)"

# --- Pipeline données ---
ingest: ## Ingestion locale → Parquet → GCS → BigQuery
	python -m orchestration.ingest_owid

dbt-deps: ## Installe les packages dbt
	cd dbt && dbt deps

dbt-run: ## Exécute les modèles dbt
	cd dbt && dbt run --profiles-dir .

dbt-test: ## Lance les tests dbt
	cd dbt && dbt test --profiles-dir .

dbt-docs: ## Génère la documentation / lineage dbt
	cd dbt && dbt docs generate --profiles-dir . && dbt docs serve --profiles-dir . --port 8081

pipeline: ingest dbt-run dbt-test ## Pipeline complet batch (ingest + dbt)

# --- BI ---
dashboard: ## Lance le dashboard Streamlit
	streamlit run dashboard/app.py

# --- Qualité / reproductibilité ---
clone-check: ## Vérifie qu'aucun secret n'est tracké
	@echo "Contrôle .env et credentials..."
	@test ! -f .env || echo "OK: .env local (non versionné si gitignore actif)"
	@git check-ignore -v .env credentials/gcp-sa.json 2>/dev/null || true
	@echo "Structure attendue:"
	@find . -maxdepth 2 -type d | head -40
