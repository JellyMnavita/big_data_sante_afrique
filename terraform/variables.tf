variable "project_id" {
  description = "ID du projet Google Cloud"
  type        = string
}

variable "region" {
  description = "Région GCP par défaut"
  type        = string
  default     = "europe-west1"
}

variable "location" {
  description = "Localisation multi-région pour GCS et BigQuery (EU ou US)"
  type        = string
  default     = "EU"
}

variable "bucket_name" {
  description = "Nom globalement unique du bucket GCS (Data Lake Télécom)"
  type        = string
}

variable "dataset_raw" {
  description = "Dataset BigQuery pour les données brutes télécom"
  type        = string
  default     = "telecom_afrique_raw"
}

variable "dataset_analytics" {
  description = "Dataset BigQuery pour les modèles dbt (Silver/Gold)"
  type        = string
  default     = "telecom_afrique_analytics"
}
