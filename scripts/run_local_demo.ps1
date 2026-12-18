# Demo locale Télécom — ingestion Parquet + dashboard Streamlit
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

if (-not (Test-Path .venv)) {
    python -m venv .venv
}
.\.venv\Scripts\Activate.ps1
pip install -q -r requirements.txt

Write-Host "==> Ingestion Télécom (local-only)" -ForegroundColor Cyan
python -m orchestration.ingest_telecom --local-only

Write-Host "==> Dashboard Streamlit Télécom" -ForegroundColor Cyan
streamlit run dashboard/app.py
