# Demo locale sans GCP — ingestion Parquet + dashboard Streamlit
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

if (-not (Test-Path .venv)) {
    python -m venv .venv
}
.\.venv\Scripts\Activate.ps1
pip install -q -r requirements.txt

Write-Host "==> Ingestion OWID (local-only)" -ForegroundColor Cyan
python -m orchestration.ingest_owid --local-only

Write-Host "==> Dashboard Streamlit" -ForegroundColor Cyan
streamlit run dashboard/app.py
