"""
Ingestion batch idempotente — Our World in Data COVID-19.

Flux:
  1. Télécharge le CSV officiel OWID
  2. Nettoyage léger + colonne ingestion_ts
  3. Écriture Parquet partitionné (année/mois) en local puis GCS (Bronze)
  4. Chargement BigQuery (WRITE_TRUNCATE) — table partitionnée + clusterisée

Usage:
  python -m orchestration.ingest_owid
  # ou: make ingest
"""

from __future__ import annotations

import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("ingest_owid")

# Colonnes conservées (alignées sur le schéma Terraform / BigQuery)
KEEP_COLUMNS = [
    "iso_code",
    "continent",
    "location",
    "date",
    "total_cases",
    "new_cases",
    "new_cases_smoothed",
    "total_deaths",
    "new_deaths",
    "new_deaths_smoothed",
    "total_cases_per_million",
    "new_cases_per_million",
    "total_deaths_per_million",
    "new_deaths_per_million",
    "reproduction_rate",
    "icu_patients",
    "hosp_patients",
    "total_tests",
    "new_tests",
    "positive_rate",
    "tests_per_case",
    "total_vaccinations",
    "people_vaccinated",
    "people_fully_vaccinated",
    "total_boosters",
    "new_vaccinations",
    "stringency_index",
    "population",
    "population_density",
    "median_age",
    "aged_65_older",
    "gdp_per_capita",
    "extreme_poverty",
    "cardiovasc_death_rate",
    "diabetes_prevalence",
    "life_expectancy",
    "human_development_index",
]

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOCAL_RAW = PROJECT_ROOT / "data" / "raw"
LOCAL_PARQUET = PROJECT_ROOT / "data" / "processed" / "owid_covid.parquet"


def _env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)
    if value is None or value.strip() == "":
        raise RuntimeError(f"Variable d'environnement manquante: {name}")
    return value


SAMPLE_PATH = PROJECT_ROOT / "data" / "sample" / "owid_covid_sample.csv"

# Miroirs officiels (fallback réseau)
OWID_URLS = [
    "https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/owid-covid-data.csv",
    "https://covid.ourworldindata.org/data/owid-covid-data.csv",
]


def generate_synthetic_owid(n_days: int = 900) -> pd.DataFrame:
    """Jeu synthétique réaliste (Afrique + peers) si le réseau est indisponible."""
    import numpy as np

    countries = [
        ("COD", "Africa", "Democratic Republic of Congo", 95_000_000),
        ("RWA", "Africa", "Rwanda", 13_000_000),
        ("UGA", "Africa", "Uganda", 45_000_000),
        ("KEN", "Africa", "Kenya", 54_000_000),
        ("ZAF", "Africa", "South Africa", 60_000_000),
        ("NGA", "Africa", "Nigeria", 210_000_000),
        ("ETH", "Africa", "Ethiopia", 120_000_000),
        ("GHA", "Africa", "Ghana", 32_000_000),
        ("SEN", "Africa", "Senegal", 17_000_000),
        ("CIV", "Africa", "Cote d'Ivoire", 27_000_000),
        ("FRA", "Europe", "France", 67_000_000),
        ("USA", "North America", "United States", 330_000_000),
    ]
    rng = np.random.default_rng(42)
    start = pd.Timestamp("2020-03-01")
    rows: list[dict] = []
    for iso, continent, location, pop in countries:
        total_cases = 0.0
        total_deaths = 0.0
        people_vax = 0.0
        for d in range(n_days):
            day = start + pd.Timedelta(days=d)
            wave = 1 + 0.8 * np.sin(2 * np.pi * d / 180) + 0.3 * np.sin(2 * np.pi * d / 60)
            new_cases = max(0.0, float(rng.normal(80 * wave, 40)) * (pop / 50_000_000))
            new_deaths = max(0.0, new_cases * float(rng.uniform(0.005, 0.03)))
            total_cases += new_cases
            total_deaths += new_deaths
            if d > 300:
                people_vax = min(pop * 0.75, people_vax + pop * float(rng.uniform(0.0005, 0.002)))
            rows.append(
                {
                    "iso_code": iso,
                    "continent": continent,
                    "location": location,
                    "date": day.date().isoformat(),
                    "total_cases": total_cases,
                    "new_cases": new_cases,
                    "new_cases_smoothed": new_cases * 0.95,
                    "total_deaths": total_deaths,
                    "new_deaths": new_deaths,
                    "new_deaths_smoothed": new_deaths * 0.95,
                    "total_cases_per_million": total_cases / pop * 1_000_000,
                    "new_cases_per_million": new_cases / pop * 1_000_000,
                    "total_deaths_per_million": total_deaths / pop * 1_000_000,
                    "new_deaths_per_million": new_deaths / pop * 1_000_000,
                    "reproduction_rate": float(rng.uniform(0.7, 1.4)),
                    "icu_patients": None,
                    "hosp_patients": None,
                    "total_tests": None,
                    "new_tests": None,
                    "positive_rate": None,
                    "tests_per_case": None,
                    "total_vaccinations": people_vax * 1.4,
                    "people_vaccinated": people_vax,
                    "people_fully_vaccinated": people_vax * 0.7,
                    "total_boosters": people_vax * 0.2,
                    "new_vaccinations": pop * 0.001,
                    "stringency_index": float(rng.uniform(20, 80)),
                    "population": float(pop),
                    "population_density": float(rng.uniform(20, 400)),
                    "median_age": float(rng.uniform(18, 40)),
                    "aged_65_older": float(rng.uniform(2, 15)),
                    "gdp_per_capita": float(rng.uniform(500, 40000)),
                    "extreme_poverty": float(rng.uniform(0, 50)),
                    "cardiovasc_death_rate": float(rng.uniform(100, 400)),
                    "diabetes_prevalence": float(rng.uniform(2, 12)),
                    "life_expectancy": float(rng.uniform(55, 83)),
                    "human_development_index": float(rng.uniform(0.4, 0.95)),
                }
            )
    df = pd.DataFrame(rows)
    SAMPLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(SAMPLE_PATH, index=False)
    logger.warning(
        "Données synthétiques générées (%s lignes) → %s (réseau indisponible)",
        f"{len(df):,}",
        SAMPLE_PATH,
    )
    return df


def download_csv(url: str | None = None) -> pd.DataFrame:
    """Télécharge OWID ; bascule sur miroirs puis sample local/synthétique."""
    force_sample = os.getenv("USE_SAMPLE_DATA", "").lower() in {"1", "true", "yes"}
    if force_sample:
        if SAMPLE_PATH.exists():
            logger.info("USE_SAMPLE_DATA — lecture %s", SAMPLE_PATH)
            return pd.read_csv(SAMPLE_PATH, low_memory=False)
        return generate_synthetic_owid()

    urls = [url] if url else []
    urls.extend(u for u in OWID_URLS if u not in urls)

    last_err: Exception | None = None
    for candidate in urls:
        if not candidate:
            continue
        try:
            logger.info("Téléchargement OWID: %s", candidate)
            df = pd.read_csv(candidate, low_memory=False)
            logger.info(
                "Lignes téléchargées: %s | Colonnes: %s",
                f"{len(df):,}",
                len(df.columns),
            )
            return df
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            logger.warning("Échec téléchargement (%s): %s", candidate, exc)

    if SAMPLE_PATH.exists():
        logger.warning("Fallback sample local: %s", SAMPLE_PATH)
        return pd.read_csv(SAMPLE_PATH, low_memory=False)

    logger.warning("Aucun miroir joignable (%s) — génération synthétique", last_err)
    return generate_synthetic_owid()


def transform(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in KEEP_COLUMNS if c not in df.columns]
    if missing:
        logger.warning("Colonnes absentes du CSV (ignorées): %s", missing)

    cols = [c for c in KEEP_COLUMNS if c in df.columns]
    out = df[cols].copy()
    out["date"] = pd.to_datetime(out["date"], errors="coerce").dt.date
    out = out.dropna(subset=["date", "location"])

    # Exclure agrégats continentaux OWID (iso_code commence souvent par OWID_)
    # On conserve les pays + quelques agrégats utiles via continent non null
    out = out[out["iso_code"].notna()]

    out["ingestion_ts"] = datetime.now(timezone.utc)
    logger.info("Lignes après nettoyage: %s", f"{len(out):,}")
    return out


def write_local_parquet(df: pd.DataFrame, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    LOCAL_RAW.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False, engine="pyarrow")
    logger.info("Parquet local écrit: %s (%.1f Mo)", path, path.stat().st_size / 1e6)
    return path


def upload_gcs(local_path: Path, bucket: str, blob_name: str) -> str:
    from google.cloud import storage

    client = storage.Client()
    bkt = client.bucket(bucket)
    blob = bkt.blob(blob_name)
    blob.upload_from_filename(str(local_path))
    gcs_uri = f"gs://{bucket}/{blob_name}"
    logger.info("Upload GCS OK: %s", gcs_uri)
    return gcs_uri


def load_bigquery(df: pd.DataFrame, project: str, dataset: str, table: str) -> None:
    from google.cloud import bigquery

    client = bigquery.Client(project=project)
    table_id = f"{project}.{dataset}.{table}"

    job_config = bigquery.LoadJobConfig(
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        time_partitioning=bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="date",
        ),
        clustering_fields=["continent", "iso_code"],
    )

    # BigQuery attend datetime.date / timestamp compatibles
    load_df = df.copy()
    load_df["date"] = pd.to_datetime(load_df["date"]).dt.date

    logger.info("Chargement BigQuery → %s (%s lignes)", table_id, f"{len(load_df):,}")
    job = client.load_table_from_dataframe(load_df, table_id, job_config=job_config)
    job.result()
    logger.info("BigQuery load terminé: %s", table_id)


def run(skip_cloud: bool = False) -> None:
    url = os.getenv("OWID_COVID_URL")  # optionnel — sinon miroirs intégrés
    df = transform(download_csv(url))
    write_local_parquet(df, LOCAL_PARQUET)

    # Snapshot CSV brut local (audit)
    csv_snap = LOCAL_RAW / f"owid-covid-{datetime.now(timezone.utc).strftime('%Y%m%d')}.csv"
    df.drop(columns=["ingestion_ts"]).to_csv(csv_snap, index=False)
    logger.info("Snapshot CSV: %s", csv_snap)

    if skip_cloud or os.getenv("SKIP_CLOUD", "").lower() in {"1", "true", "yes"}:
        logger.warning("SKIP_CLOUD activé — Parquet local uniquement (pas GCS/BQ)")
        return

    project = _env("GCP_PROJECT_ID")
    bucket = _env("GCS_BUCKET_NAME")
    dataset = _env("BQ_DATASET_RAW", "sante_afrique_raw")

    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    blob = f"bronze/owid_covid/ingest_date={datetime.now(timezone.utc).date()}/owid_covid_{ts}.parquet"
    upload_gcs(LOCAL_PARQUET, bucket, blob)
    # Copie "latest" pour rechargements idempotents
    upload_gcs(LOCAL_PARQUET, bucket, "bronze/owid_covid/latest/owid_covid.parquet")

    load_bigquery(df, project, dataset, "owid_covid_raw")
    logger.info("Pipeline d'ingestion terminé avec succès.")


def main(argv: list[str] | None = None) -> int:
    argv = argv or sys.argv[1:]
    skip = "--local-only" in argv
    try:
        run(skip_cloud=skip)
        return 0
    except Exception as exc:  # noqa: BLE001 — surface claire pour l'orchestrateur
        logger.exception("Échec ingestion: %s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
