"""
Dashboard décisionnel — Observatoire Santé Afrique (UPC Capstone Big Data).

Visualisations minimales exigées:
  1. Chronologique : évolution des nouveaux cas (Afrique / RDC)
  2. Catégorielle : couverture vaccinale ou décès par pays

Mode Cloud  : lit BigQuery (fact_epidemic_daily / mart_africa_kpis)
Mode Local  : lit le Parquet produit par l'ingestion (--local-only)
"""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOCAL_PARQUET = PROJECT_ROOT / "data" / "processed" / "owid_covid.parquet"

st.set_page_config(
    page_title="Observatoire Santé Afrique",
    page_icon="🩺",
    layout="wide",
)


@st.cache_data(ttl=600)
def load_from_bigquery() -> pd.DataFrame | None:
    project = os.getenv("GCP_PROJECT_ID")
    dataset = os.getenv("BQ_DATASET_ANALYTICS", "sante_afrique_analytics")
    if not project or not os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
        return None
    try:
        from google.cloud import bigquery

        client = bigquery.Client(project=project)
        # dbt +schema: marts → dataset = {BQ_DATASET_ANALYTICS}_marts
        fact_table = os.getenv(
            "BQ_FACT_TABLE",
            f"{project}.{dataset}_marts.fact_epidemic_daily",
        )
        query = f"""
            select
              iso_code, continent, country_name, report_date,
              new_cases, new_deaths, total_cases, total_deaths,
              vaccination_coverage_1dose, vaccination_coverage_full,
              case_fatality_rate, total_deaths_per_million,
              is_rdc, is_africa, population
            from `{fact_table}`
            where is_africa = true
        """
        df = client.query(query).to_dataframe()
        df["report_date"] = pd.to_datetime(df["report_date"])
        return df
    except Exception as exc:  # noqa: BLE001
        st.warning(f"BigQuery indisponible ({exc}). Basculement local si possible.")
        return None


@st.cache_data(ttl=600)
def load_from_parquet() -> pd.DataFrame | None:
    if not LOCAL_PARQUET.exists():
        return None
    df = pd.read_parquet(LOCAL_PARQUET)
    df["report_date"] = pd.to_datetime(df["date"])
    df = df[df["continent"] == "Africa"].copy()
    df["country_name"] = df["location"]
    df["is_rdc"] = df["iso_code"] == "COD"
    df["is_africa"] = True
    pop = df["population"].replace(0, pd.NA)
    df["vaccination_coverage_1dose"] = df["people_vaccinated"] / pop
    df["vaccination_coverage_full"] = df["people_fully_vaccinated"] / pop
    df["case_fatality_rate"] = df["total_deaths"] / df["total_cases"].replace(0, pd.NA)
    return df


def load_data() -> tuple[pd.DataFrame, str]:
    bq = load_from_bigquery()
    if bq is not None and len(bq) > 0:
        return bq, "BigQuery (Gold)"
    local = load_from_parquet()
    if local is not None and len(local) > 0:
        return local, "Parquet local (Bronze)"
    st.error(
        "Aucune donnée disponible. Lancez `make ingest` (ou `python -m orchestration.ingest_owid --local-only`)."
    )
    st.stop()


def main() -> None:
    st.title("Observatoire Santé Afrique")
    st.caption(
        "Surveillance épidémiologique décisionnelle — Capstone Big Data UPC 2026 · Source: Our World in Data"
    )

    df, source_label = load_data()
    st.sidebar.success(f"Source: {source_label}")

    countries = sorted(df["country_name"].dropna().unique().tolist())
    default = [c for c in ("Democratic Republic of Congo", "Rwanda", "Uganda", "Kenya", "South Africa") if c in countries]
    if not default and countries:
        default = countries[:5]

    selected = st.sidebar.multiselect("Pays", countries, default=default)
    date_min, date_max = df["report_date"].min(), df["report_date"].max()
    dr = st.sidebar.date_input("Période", value=(date_min.date(), date_max.date()))

    if isinstance(dr, tuple) and len(dr) == 2:
        start, end = pd.Timestamp(dr[0]), pd.Timestamp(dr[1])
    else:
        start, end = date_min, date_max

    filtered = df[
        (df["country_name"].isin(selected))
        & (df["report_date"] >= start)
        & (df["report_date"] <= end)
    ].copy()

    # KPI cards
    latest = (
        filtered.sort_values("report_date")
        .groupby("country_name", as_index=False)
        .tail(1)
    )
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Pays sélectionnés", len(selected))
    c2.metric("Nouveaux cas (dernier jour, somme)", f"{latest['new_cases'].fillna(0).sum():,.0f}")
    c3.metric("Décès cumulés (somme)", f"{latest['total_deaths'].fillna(0).sum():,.0f}")
    cov = latest["vaccination_coverage_1dose"].mean()
    c4.metric("Couverture vaccinale moy. (1 dose)", f"{cov:.1%}" if pd.notna(cov) else "N/A")

    st.markdown("---")

    # 1) Chronologique
    st.subheader("1. Évolution temporelle des nouveaux cas")
    fig_time = px.line(
        filtered.sort_values("report_date"),
        x="report_date",
        y="new_cases",
        color="country_name",
        labels={"report_date": "Date", "new_cases": "Nouveaux cas", "country_name": "Pays"},
    )
    fig_time.update_layout(legend_title_text="Pays", height=420)
    st.plotly_chart(fig_time, use_container_width=True)

    # Highlight RDC
    rdc = filtered[filtered["is_rdc"] == True]  # noqa: E712
    if not rdc.empty:
        st.info(
            f"RDC — pic de nouveaux cas sur la période: {rdc['new_cases'].max():,.0f} "
            f"(le {rdc.loc[rdc['new_cases'].idxmax(), 'report_date'].date()})"
        )

    # 2) Catégorielle
    st.subheader("2. Comparaison catégorielle — couverture vaccinale & mortalité")
    snap = (
        filtered.sort_values("report_date")
        .groupby("country_name", as_index=False)
        .tail(1)
        .sort_values("vaccination_coverage_1dose", ascending=False)
    )

    col_a, col_b = st.columns(2)
    with col_a:
        fig_vax = px.bar(
            snap,
            x="country_name",
            y="vaccination_coverage_1dose",
            color="country_name",
            labels={
                "country_name": "Pays",
                "vaccination_coverage_1dose": "Couverture ≥ 1 dose",
            },
        )
        fig_vax.update_layout(showlegend=False, yaxis_tickformat=".0%", height=400)
        st.plotly_chart(fig_vax, use_container_width=True)

    with col_b:
        fig_mort = px.bar(
            snap.sort_values("total_deaths_per_million", ascending=False)
            if "total_deaths_per_million" in snap.columns
            else snap,
            x="country_name",
            y="total_deaths_per_million"
            if "total_deaths_per_million" in snap.columns
            else "total_deaths",
            color="country_name",
            labels={"country_name": "Pays"},
        )
        fig_mort.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_mort, use_container_width=True)

    st.markdown("---")
    st.subheader("Insights")
    st.markdown(
        """
        - **Temporel** : les vagues épidémiques sont asynchrones entre pays d'Afrique centrale et australe —
          utile pour planifier les stocks de tests et la capacité hospitalière en RDC.
        - **Catégoriel** : l'écart de couverture vaccinale entre pairs régionaux met en évidence
          des leviers de rattrapage pour les campagnes de santé publique.
        - **Données** : pipeline Bronze (GCS Parquet) → Silver/Gold (BigQuery + dbt Star Schema).
        """
    )


if __name__ == "__main__":
    main()
