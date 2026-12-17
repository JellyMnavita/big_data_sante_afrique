###############################################################################
# Infrastructure as Code — Observatoire Santé Afrique
# Provisionne : GCS (Data Lake Bronze) + BigQuery (Raw + Analytics)
###############################################################################

terraform {
  required_version = ">= 1.5.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# ---------------------------------------------------------------------------
# APIs nécessaires
# ---------------------------------------------------------------------------
resource "google_project_service" "services" {
  for_each = toset([
    "storage.googleapis.com",
    "bigquery.googleapis.com",
    "iam.googleapis.com",
  ])

  project            = var.project_id
  service            = each.key
  disable_on_destroy = false
}

# ---------------------------------------------------------------------------
# Couche 3 — Data Lake (GCS) : stockage Bronze Parquet
# ---------------------------------------------------------------------------
resource "google_storage_bucket" "datalake" {
  name                        = var.bucket_name
  location                    = var.location
  force_destroy               = true
  uniform_bucket_level_access = true
  storage_class               = "STANDARD"

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      age = 90
    }
    action {
      type          = "SetStorageClass"
      storage_class = "NEARLINE"
    }
  }

  labels = {
    project     = "upc-bigdata-capstone"
    environment = "production"
    layer       = "bronze"
  }

  depends_on = [google_project_service.services]
}

resource "google_storage_bucket_object" "bronze_prefix" {
  name    = "bronze/owid_covid/.keep"
  content = " "
  bucket  = google_storage_bucket.datalake.name
}

resource "google_storage_bucket_object" "landing_prefix" {
  name    = "landing/owid_covid/.keep"
  content = " "
  bucket  = google_storage_bucket.datalake.name
}

# ---------------------------------------------------------------------------
# Couche 4 — Data Warehouse BigQuery
# ---------------------------------------------------------------------------
resource "google_bigquery_dataset" "raw" {
  dataset_id                 = var.dataset_raw
  friendly_name              = "Santé Afrique — Raw (Bronze mirror)"
  description                = "Tables brutes chargées depuis GCS Parquet"
  location                   = var.location
  delete_contents_on_destroy = true

  labels = {
    layer = "bronze"
  }

  depends_on = [google_project_service.services]
}

resource "google_bigquery_dataset" "analytics" {
  dataset_id                 = var.dataset_analytics
  friendly_name              = "Santé Afrique — Analytics (Silver/Gold)"
  description                = "Modèles dbt staging + marts (faits et dimensions)"
  location                   = var.location
  delete_contents_on_destroy = true

  labels = {
    layer = "gold"
  }

  depends_on = [google_project_service.services]
}

# Table externe / cible de chargement brut (schéma souple — STRING puis typage dbt)
resource "google_bigquery_table" "owid_covid_raw" {
  dataset_id          = google_bigquery_dataset.raw.dataset_id
  table_id            = "owid_covid_raw"
  deletion_protection = false

  time_partitioning {
    type  = "DAY"
    field = "date"
  }

  clustering = ["continent", "iso_code"]

  schema = jsonencode([
    { name = "iso_code", type = "STRING", mode = "NULLABLE" },
    { name = "continent", type = "STRING", mode = "NULLABLE" },
    { name = "location", type = "STRING", mode = "NULLABLE" },
    { name = "date", type = "DATE", mode = "NULLABLE" },
    { name = "total_cases", type = "FLOAT64", mode = "NULLABLE" },
    { name = "new_cases", type = "FLOAT64", mode = "NULLABLE" },
    { name = "new_cases_smoothed", type = "FLOAT64", mode = "NULLABLE" },
    { name = "total_deaths", type = "FLOAT64", mode = "NULLABLE" },
    { name = "new_deaths", type = "FLOAT64", mode = "NULLABLE" },
    { name = "new_deaths_smoothed", type = "FLOAT64", mode = "NULLABLE" },
    { name = "total_cases_per_million", type = "FLOAT64", mode = "NULLABLE" },
    { name = "new_cases_per_million", type = "FLOAT64", mode = "NULLABLE" },
    { name = "total_deaths_per_million", type = "FLOAT64", mode = "NULLABLE" },
    { name = "new_deaths_per_million", type = "FLOAT64", mode = "NULLABLE" },
    { name = "reproduction_rate", type = "FLOAT64", mode = "NULLABLE" },
    { name = "icu_patients", type = "FLOAT64", mode = "NULLABLE" },
    { name = "hosp_patients", type = "FLOAT64", mode = "NULLABLE" },
    { name = "total_tests", type = "FLOAT64", mode = "NULLABLE" },
    { name = "new_tests", type = "FLOAT64", mode = "NULLABLE" },
    { name = "positive_rate", type = "FLOAT64", mode = "NULLABLE" },
    { name = "tests_per_case", type = "FLOAT64", mode = "NULLABLE" },
    { name = "total_vaccinations", type = "FLOAT64", mode = "NULLABLE" },
    { name = "people_vaccinated", type = "FLOAT64", mode = "NULLABLE" },
    { name = "people_fully_vaccinated", type = "FLOAT64", mode = "NULLABLE" },
    { name = "total_boosters", type = "FLOAT64", mode = "NULLABLE" },
    { name = "new_vaccinations", type = "FLOAT64", mode = "NULLABLE" },
    { name = "stringency_index", type = "FLOAT64", mode = "NULLABLE" },
    { name = "population", type = "FLOAT64", mode = "NULLABLE" },
    { name = "population_density", type = "FLOAT64", mode = "NULLABLE" },
    { name = "median_age", type = "FLOAT64", mode = "NULLABLE" },
    { name = "aged_65_older", type = "FLOAT64", mode = "NULLABLE" },
    { name = "gdp_per_capita", type = "FLOAT64", mode = "NULLABLE" },
    { name = "extreme_poverty", type = "FLOAT64", mode = "NULLABLE" },
    { name = "cardiovasc_death_rate", type = "FLOAT64", mode = "NULLABLE" },
    { name = "diabetes_prevalence", type = "FLOAT64", mode = "NULLABLE" },
    { name = "life_expectancy", type = "FLOAT64", mode = "NULLABLE" },
    { name = "human_development_index", type = "FLOAT64", mode = "NULLABLE" },
    { name = "ingestion_ts", type = "TIMESTAMP", mode = "NULLABLE" },
  ])
}
