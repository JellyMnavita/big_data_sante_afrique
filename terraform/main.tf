###############################################################################
# Infrastructure as Code — Télécom Afrique (UPC Capstone)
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
    project     = "upc-bigdata-telecom"
    environment = "production"
    layer       = "bronze"
    domain      = "telecom"
  }

  depends_on = [google_project_service.services]
}

resource "google_storage_bucket_object" "bronze_prefix" {
  name    = "bronze/telecom/.keep"
  content = " "
  bucket  = google_storage_bucket.datalake.name
}

resource "google_storage_bucket_object" "landing_prefix" {
  name    = "landing/telecom/.keep"
  content = " "
  bucket  = google_storage_bucket.datalake.name
}

resource "google_bigquery_dataset" "raw" {
  dataset_id                 = var.dataset_raw
  friendly_name              = "Télécom Afrique — Raw (Bronze)"
  description                = "Indicateurs ICT / marché télécom bruts (Parquet GCS)"
  location                   = var.location
  delete_contents_on_destroy = true

  labels = {
    layer  = "bronze"
    domain = "telecom"
  }

  depends_on = [google_project_service.services]
}

resource "google_bigquery_dataset" "analytics" {
  dataset_id                 = var.dataset_analytics
  friendly_name              = "Télécom Afrique — Analytics (Silver/Gold)"
  description                = "Modèles dbt staging + marts (faits et dimensions)"
  location                   = var.location
  delete_contents_on_destroy = true

  labels = {
    layer  = "gold"
    domain = "telecom"
  }

  depends_on = [google_project_service.services]
}

resource "google_bigquery_table" "telecom_indicators_raw" {
  dataset_id          = google_bigquery_dataset.raw.dataset_id
  table_id            = "telecom_indicators_raw"
  deletion_protection = false

  time_partitioning {
    type  = "DAY"
    field = "report_date"
  }

  clustering = ["region", "iso_code"]

  schema = jsonencode([
    { name = "iso_code", type = "STRING", mode = "NULLABLE" },
    { name = "country_name", type = "STRING", mode = "NULLABLE" },
    { name = "region", type = "STRING", mode = "NULLABLE" },
    { name = "report_date", type = "DATE", mode = "NULLABLE" },
    { name = "year", type = "INT64", mode = "NULLABLE" },
    { name = "month", type = "INT64", mode = "NULLABLE" },
    { name = "mobile_subs_per_100", type = "FLOAT64", mode = "NULLABLE" },
    { name = "internet_users_pct", type = "FLOAT64", mode = "NULLABLE" },
    { name = "fixed_broadband_per_100", type = "FLOAT64", mode = "NULLABLE" },
    { name = "arpu_usd", type = "FLOAT64", mode = "NULLABLE" },
    { name = "data_traffic_pb", type = "FLOAT64", mode = "NULLABLE" },
    { name = "active_subscribers_millions", type = "FLOAT64", mode = "NULLABLE" },
    { name = "churn_rate_pct", type = "FLOAT64", mode = "NULLABLE" },
    { name = "population", type = "INT64", mode = "NULLABLE" },
    { name = "is_rdc", type = "BOOL", mode = "NULLABLE" },
    { name = "is_africa", type = "BOOL", mode = "NULLABLE" },
    { name = "ingestion_ts", type = "TIMESTAMP", mode = "NULLABLE" },
  ])
}
