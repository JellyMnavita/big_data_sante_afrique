"""
Ingestion batch — indicateurs télécoms Afrique (focus RDC).

Source primaire : Banque mondiale (ICT) si réseau OK.
Fallback : série mensuelle synthétique réaliste (pays × mois).

Usage:
  python -m orchestration.ingest_telecom --local-only
  python -m orchestration.ingest_telecom
"""

from __future__ import annotations

import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("ingest_telecom")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOCAL_PARQUET = PROJECT_ROOT / "data" / "processed" / "telecom_afrique.parquet"
SAMPLE_CSV = PROJECT_ROOT / "data" / "sample" / "telecom_afrique_sample.csv"

# Pays focus Afrique + pairs régionaux
COUNTRIES = [
    ("COD", "Democratic Republic of Congo", "Afrique centrale"),
    ("COG", "Congo", "Afrique centrale"),
    ("RWA", "Rwanda", "Afrique centrale"),
    ("UGA", "Uganda", "Afrique de l'Est"),
    ("KEN", "Kenya", "Afrique de l'Est"),
    ("TZA", "Tanzania", "Afrique de l'Est"),
    ("ETH", "Ethiopia", "Afrique de l'Est"),
    ("NGA", "Nigeria", "Afrique de l'Ouest"),
    ("GHA", "Ghana", "Afrique de l'Ouest"),
    ("SEN", "Senegal", "Afrique de l'Ouest"),
    ("CIV", "Cote d'Ivoire", "Afrique de l'Ouest"),
    ("CMR", "Cameroon", "Afrique centrale"),
    ("ZAF", "South Africa", "Afrique australe"),
    ("ZMB", "Zambia", "Afrique australe"),
    ("AGO", "Angola", "Afrique australe"),
    ("MOZ", "Mozambique", "Afrique australe"),
    ("MAR", "Morocco", "Afrique du Nord"),
    ("EGY", "Egypt", "Afrique du Nord"),
    ("TUN", "Tunisia", "Afrique du Nord"),
    ("DZA", "Algeria", "Afrique du Nord"),
]

WB_INDICATORS = {
    "IT.CEL.SETS.P2": "mobile_subs_per_100",
    "IT.NET.USER.ZS": "internet_users_pct",
    "IT.NET.BBND.P2": "fixed_broadband_per_100",
}


def generate_synthetic(n_months: int = 120) -> pd.DataFrame:
    """Série mensuelle télécom (pays × mois) — volume Big Data étudiant."""
    rng = np.random.default_rng(7)
    start = pd.Timestamp("2015-01-01")
    rows: list[dict] = []

    for iso, name, region in COUNTRIES:
        # trajectoires de base différenciées (RDC plus bas au départ)
        base_mobile = 28.0 if iso == "COD" else float(rng.uniform(35, 85))
        base_inet = 8.0 if iso == "COD" else float(rng.uniform(10, 55))
        base_bb = 0.3 if iso == "COD" else float(rng.uniform(0.5, 12))
        base_arpu = 3.5 if iso == "COD" else float(rng.uniform(4, 18))
        pop = 95_000_000 if iso == "COD" else int(rng.integers(5_000_000, 120_000_000))

        for m in range(n_months):
            month = start + pd.DateOffset(months=m)
            growth = m / n_months
            mobile = min(140.0, base_mobile + growth * float(rng.uniform(25, 55)) + float(rng.normal(0, 1.2)))
            internet = min(95.0, base_inet + growth * float(rng.uniform(15, 45)) + float(rng.normal(0, 0.8)))
            broadband = min(40.0, base_bb + growth * float(rng.uniform(1, 15)) + abs(float(rng.normal(0, 0.2))))
            arpu = max(1.0, base_arpu + growth * float(rng.uniform(-1, 4)) + float(rng.normal(0, 0.15)))
            data_traffic_pb = max(0.1, (internet / 100) * (pop / 1e6) * float(rng.uniform(0.8, 2.5)) * (1 + growth))
            active_subs_m = (mobile / 100) * (pop / 1e6)
            churn = max(0.5, float(rng.normal(3.5 if iso == "COD" else 2.2, 0.4)))
            rows.append(
                {
                    "iso_code": iso,
                    "country_name": name,
                    "region": region,
                    "report_date": month.date().isoformat(),
                    "year": month.year,
                    "month": month.month,
                    "mobile_subs_per_100": round(mobile, 2),
                    "internet_users_pct": round(internet, 2),
                    "fixed_broadband_per_100": round(broadband, 2),
                    "arpu_usd": round(arpu, 2),
                    "data_traffic_pb": round(data_traffic_pb, 3),
                    "active_subscribers_millions": round(active_subs_m, 3),
                    "churn_rate_pct": round(churn, 2),
                    "population": pop,
                    "is_rdc": iso == "COD",
                    "is_africa": True,
                }
            )

    df = pd.DataFrame(rows)
    SAMPLE_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(SAMPLE_CSV, index=False)
    logger.info("Synthétique télécom: %s lignes → %s", f"{len(df):,}", SAMPLE_CSV)
    return df


def fetch_world_bank() -> pd.DataFrame | None:
    """Tente de récupérer les indicateurs ICT Banque mondiale (annuels)."""
    codes = ";".join(c[0] for c in COUNTRIES)
    frames: list[pd.DataFrame] = []
    try:
        for ind_code, col_name in WB_INDICATORS.items():
            url = (
                f"https://api.worldbank.org/v2/country/{codes}/indicator/{ind_code}"
                f"?format=json&per_page=20000&date=2000:2024"
            )
            logger.info("World Bank: %s", ind_code)
            resp = requests.get(url, timeout=60)
            resp.raise_for_status()
            payload = resp.json()
            if not isinstance(payload, list) or len(payload) < 2:
                return None
            records = []
            for item in payload[1] or []:
                if item.get("value") is None:
                    continue
                records.append(
                    {
                        "iso_code": item["countryiso3code"],
                        "country_name": item["country"]["value"],
                        "year": int(item["date"]),
                        col_name: float(item["value"]),
                    }
                )
            if not records:
                return None
            frames.append(pd.DataFrame(records))
    except Exception as exc:  # noqa: BLE001
        logger.warning("World Bank indisponible: %s", exc)
        return None

    out = frames[0]
    for f in frames[1:]:
        out = out.merge(f, on=["iso_code", "country_name", "year"], how="outer")
    # Enrichir en mensuel approximatif pour plus de granularité dashboard
    monthly_rows = []
    region_map = {c[0]: c[2] for c in COUNTRIES}
    name_map = {c[0]: c[1] for c in COUNTRIES}
    for _, row in out.iterrows():
        for month in range(1, 13):
            monthly_rows.append(
                {
                    "iso_code": row["iso_code"],
                    "country_name": name_map.get(row["iso_code"], row["country_name"]),
                    "region": region_map.get(row["iso_code"], "Afrique"),
                    "report_date": f"{int(row['year']):04d}-{month:02d}-01",
                    "year": int(row["year"]),
                    "month": month,
                    "mobile_subs_per_100": row.get("mobile_subs_per_100"),
                    "internet_users_pct": row.get("internet_users_pct"),
                    "fixed_broadband_per_100": row.get("fixed_broadband_per_100"),
                    "arpu_usd": None,
                    "data_traffic_pb": None,
                    "active_subscribers_millions": None,
                    "churn_rate_pct": None,
                    "population": None,
                    "is_rdc": row["iso_code"] == "COD",
                    "is_africa": True,
                }
            )
    df = pd.DataFrame(monthly_rows)
    logger.info("World Bank enrichi mensuel: %s lignes", f"{len(df):,}")
    return df


def transform(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["report_date"] = pd.to_datetime(out["report_date"]).dt.date
    out["ingestion_ts"] = datetime.now(timezone.utc)
    out = out.dropna(subset=["iso_code", "report_date"])
    return out


def write_parquet(df: pd.DataFrame) -> Path:
    LOCAL_PARQUET.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(LOCAL_PARQUET, index=False)
    logger.info("Parquet: %s (%.1f Mo)", LOCAL_PARQUET, LOCAL_PARQUET.stat().st_size / 1e6)
    return LOCAL_PARQUET


def upload_and_bq(df: pd.DataFrame) -> None:
    from google.cloud import bigquery, storage

    project = os.environ["GCP_PROJECT_ID"]
    bucket = os.environ["GCS_BUCKET_NAME"]
    dataset = os.getenv("BQ_DATASET_RAW", "telecom_afrique_raw")

    gcs = storage.Client()
    blob = f"bronze/telecom/ingest_date={datetime.now(timezone.utc).date()}/telecom.parquet"
    gcs.bucket(bucket).blob(blob).upload_from_filename(str(LOCAL_PARQUET))
    gcs.bucket(bucket).blob("bronze/telecom/latest/telecom.parquet").upload_from_filename(str(LOCAL_PARQUET))
    logger.info("GCS OK: gs://%s/%s", bucket, blob)

    client = bigquery.Client(project=project)
    table_id = f"{project}.{dataset}.telecom_indicators_raw"
    job_config = bigquery.LoadJobConfig(
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        time_partitioning=bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="report_date",
        ),
        clustering_fields=["region", "iso_code"],
    )
    load_df = df.copy()
    load_df["report_date"] = pd.to_datetime(load_df["report_date"]).dt.date
    client.load_table_from_dataframe(load_df, table_id, job_config=job_config).result()
    logger.info("BigQuery OK: %s", table_id)


def run(skip_cloud: bool = False) -> None:
    force_sample = os.getenv("USE_SAMPLE_DATA", "").lower() in {"1", "true", "yes"}
    if force_sample:
        df = transform(generate_synthetic())
    else:
        wb = fetch_world_bank()
        df = transform(wb if wb is not None and len(wb) > 100 else generate_synthetic())

    write_parquet(df)
    if skip_cloud or os.getenv("SKIP_CLOUD", "").lower() in {"1", "true", "yes"}:
        logger.warning("SKIP_CLOUD — Parquet local uniquement")
        return
    upload_and_bq(df)
    logger.info("Pipeline télécom terminé.")


def main(argv: list[str] | None = None) -> int:
    argv = argv or sys.argv[1:]
    try:
        run(skip_cloud="--local-only" in argv)
        return 0
    except Exception as exc:  # noqa: BLE001
        logger.exception("Échec: %s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
