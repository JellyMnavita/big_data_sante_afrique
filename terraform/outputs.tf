output "datalake_bucket" {
  description = "Nom du bucket GCS Data Lake"
  value       = google_storage_bucket.datalake.name
}

output "datalake_url" {
  description = "URL gs:// du Data Lake"
  value       = "gs://${google_storage_bucket.datalake.name}"
}

output "bq_dataset_raw" {
  description = "Dataset BigQuery raw"
  value       = google_bigquery_dataset.raw.dataset_id
}

output "bq_dataset_analytics" {
  description = "Dataset BigQuery analytics (dbt)"
  value       = google_bigquery_dataset.analytics.dataset_id
}

output "bq_raw_table" {
  description = "Table brute télécom (partitionnée + clusterisée)"
  value       = "${var.project_id}.${google_bigquery_dataset.raw.dataset_id}.${google_bigquery_table.telecom_indicators_raw.table_id}"
}
