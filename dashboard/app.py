"""
Dashboard Télécom Afrique — Capstone Big Data UPC 2026
Groupe : ISAMBO · LUKALI · MAWEJA
"""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TELECOM_PARQUET = PROJECT_ROOT / "data" / "processed" / "telecom_afrique.parquet"

GROUP = [
    {"matricule": "SI023922", "Nom": "ISAMBO", "Postnom": "ELIKA", "Prénom": "LOUIS"},
    {"Matricule": "SI013522", "Nom": "LUKALI", "Postnom": "BUKASA", "Prénom": "DANIEL"},
    {"Matricule": "SI004022", "Nom": "MAWEJA", "Postnom": "NAVITA", "Prénom": "JELLY"},
]

# Palette télécom
C_NAVY = "#0B1F33"
C_TEAL = "#00A3A1"
C_CYAN = "#3DDCFF"
C_ORANGE = "#FF8A3D"
C_BG = "#F4F7FA"
C_CARD = "#FFFFFF"

st.set_page_config(
    page_title="Télécom Afrique | UPC Big Data",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Space+Grotesk:wght@500;700&display=swap');

  .stApp {{
    background: linear-gradient(165deg, #0B1F33 0%, #102A43 42%, #0E3D4A 100%);
    font-family: 'DM Sans', sans-serif;
  }}
  [data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #071626 0%, #0B1F33 100%);
    border-right: 1px solid rgba(61,220,255,0.15);
  }}
  [data-testid="stSidebar"] * {{ color: #D7E6F0 !important; }}
  h1, h2, h3, .hero-brand {{
    font-family: 'Space Grotesk', sans-serif !important;
  }}
  .hero {{
    background: linear-gradient(120deg, rgba(0,163,161,0.25), rgba(61,220,255,0.08));
    border: 1px solid rgba(61,220,255,0.25);
    border-radius: 18px;
    padding: 1.4rem 1.6rem 1.2rem 1.6rem;
    margin-bottom: 1.2rem;
  }}
  .hero-brand {{
    font-size: 2.35rem;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: 0.04em;
    margin: 0;
  }}
  .hero-sub {{
    color: #9FB6C7;
    font-size: 1.02rem;
    margin-top: 0.35rem;
  }}
  .pill {{
    display: inline-block;
    background: {C_TEAL};
    color: white !important;
    padding: 0.2rem 0.7rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    margin-bottom: 0.6rem;
  }}
  .kpi-card {{
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(61,220,255,0.18);
    border-radius: 14px;
    padding: 1rem 1.1rem;
    backdrop-filter: blur(6px);
  }}
  .kpi-label {{ color: #8FA7B8; font-size: 0.8rem; margin-bottom: 0.25rem; }}
  .kpi-value {{ color: #FFFFFF; font-size: 1.55rem; font-weight: 700; font-family: 'Space Grotesk', sans-serif; }}
  .section-title {{
    color: #FFFFFF !important;
    font-size: 1.25rem !important;
    margin-top: 0.4rem !important;
  }}
  .member-card {{
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(0,163,161,0.35);
    border-radius: 12px;
    padding: 0.85rem 1rem;
    margin-bottom: 0.5rem;
  }}
  .member-name {{ color: #FFFFFF; font-weight: 700; }}
  .member-id {{ color: {C_CYAN}; font-size: 0.82rem; font-family: monospace; }}
  .insight-box {{
    background: rgba(0,163,161,0.12);
    border-left: 4px solid {C_TEAL};
    border-radius: 0 12px 12px 0;
    padding: 0.9rem 1.1rem;
    color: #D5E7F0;
  }}
  div[data-testid="stMetricValue"] {{ color: #fff !important; }}
  div[data-testid="stMetricLabel"] {{ color: #9FB6C7 !important; }}
  .stMarkdown, .stCaption, label, p {{ color: #D7E6F0 !important; }}
  [data-testid="stHeader"] {{ background: rgba(0,0,0,0); }}
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data(ttl=600)
def load_telecom() -> tuple[pd.DataFrame | None, str]:
    if TELECOM_PARQUET.exists():
        df = pd.read_parquet(TELECOM_PARQUET)
        df["report_date"] = pd.to_datetime(df["report_date"])
        return df, "Parquet Télécom (Bronze)"

    # BigQuery optionnel
    project = os.getenv("GCP_PROJECT_ID")
    analytics = os.getenv("BQ_DATASET_ANALYTICS", "telecom_afrique_analytics")
    raw = os.getenv("BQ_DATASET_RAW", "telecom_afrique_raw")
    if project and os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
        try:
            from google.cloud import bigquery

            client = bigquery.Client(project=project)
            fact = os.getenv(
                "BQ_FACT_TABLE",
                f"{project}.{analytics}_marts.fact_telecom_monthly",
            )
            try:
                q = f"select * from `{fact}` where is_africa = true"
                df = client.query(q).to_dataframe()
            except Exception:
                q = f"select * from `{project}.{raw}.telecom_indicators_raw` where is_africa = true"
                df = client.query(q).to_dataframe()
            if len(df) > 0:
                df["report_date"] = pd.to_datetime(df["report_date"])
                return df, "BigQuery (Télécom Gold/Raw)"
        except Exception:
            pass
    return None, ""


def plot_layout(fig: go.Figure, height: int = 420) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(11,31,51,0.35)",
        font=dict(color="#D7E6F0", family="DM Sans"),
        legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", yanchor="bottom", y=1.02),
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis=dict(gridcolor="rgba(255,255,255,0.06)", zeroline=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.06)", zeroline=False),
    )
    return fig


def kpi_html(label: str, value: str) -> str:
    return f'<div class="kpi-card"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div></div>'


def main() -> None:
    # —— Hero ——
    st.markdown(
        """
        <div class="hero">
          <div class="pill">CAPSTONE BIG DATA · UPC FASI 2026 · DOMAINE TÉLÉCOM</div>
          <p class="hero-brand">TÉLÉCOM AFRIQUE</p>
          <p class="hero-sub">
            Observatoire décisionnel — pénétration mobile, Internet &amp; performance marché · focus RDC
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    df, source = load_telecom()
    if df is None or df.empty:
        st.error(
            "Aucune donnée télécom. Lancez : `python -m orchestration.ingest_telecom --local-only`"
        )
        st.stop()

    # —— Sidebar ——
    with st.sidebar:
        st.markdown("### 📡 Filtres")
        st.caption(f"Source : {source}")

        regions = sorted(df["region"].dropna().unique().tolist()) if "region" in df.columns else []
        sel_regions = st.multiselect("Régions", regions, default=regions)

        base = df[df["region"].isin(sel_regions)] if sel_regions else df
        countries = sorted(base["country_name"].dropna().unique().tolist())
        default = [c for c in (
            "Democratic Republic of Congo", "Rwanda", "Kenya", "Nigeria", "South Africa", "Senegal"
        ) if c in countries] or countries[:5]
        selected = st.multiselect("Pays", countries, default=default)

        dmin, dmax = base["report_date"].min(), base["report_date"].max()
        years = sorted(base["year"].dropna().unique().tolist()) if "year" in base.columns else []
        if years:
            y0, y1 = st.select_slider("Période (années)", options=years, value=(years[0], years[-1]))
            start, end = pd.Timestamp(f"{int(y0)}-01-01"), pd.Timestamp(f"{int(y1)}-12-31")
        else:
            start, end = dmin, dmax

        st.markdown("---")
        st.markdown("### 👥 Groupe Télécom")
        for m in GROUP:
            st.markdown(
                f"""
                <div class="member-card">
                  <div class="member-name">{m['Prénom']} {m['Nom']} {m['Postnom']}</div>
                  <div class="member-id">{m['Matricule']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.caption("Master Big Data Analytics — UPC")

    filtered = df[
        (df["country_name"].isin(selected))
        & (df["report_date"] >= start)
        & (df["report_date"] <= end)
    ].copy()
    if filtered.empty:
        st.warning("Aucun point pour cette sélection.")
        st.stop()

    latest = filtered.sort_values("report_date").groupby("country_name", as_index=False).tail(1)
    rdc_latest = latest[latest.get("is_rdc", False) == True]  # noqa: E712

    # —— KPIs ——
    k1, k2, k3, k4 = st.columns(4)
    mobile_avg = latest["mobile_subs_per_100"].mean()
    inet_avg = latest["internet_users_pct"].mean()
    rdc_mobile = float(rdc_latest["mobile_subs_per_100"].iloc[0]) if len(rdc_latest) else None
    churn_avg = latest["churn_rate_pct"].mean() if "churn_rate_pct" in latest.columns else None

    with k1:
        st.markdown(kpi_html("Pays suivis", str(len(selected))), unsafe_allow_html=True)
    with k2:
        st.markdown(
            kpi_html("Mobile / 100 hab. (moy.)", f"{mobile_avg:.1f}" if pd.notna(mobile_avg) else "—"),
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            kpi_html("Internet % pop. (moy.)", f"{inet_avg:.1f}%" if pd.notna(inet_avg) else "—"),
            unsafe_allow_html=True,
        )
    with k4:
        val = f"{rdc_mobile:.1f}" if rdc_mobile is not None else (f"{churn_avg:.1f}%" if churn_avg else "—")
        label = "RDC — mobile / 100" if rdc_mobile is not None else "Churn moyen"
        st.markdown(kpi_html(label, val), unsafe_allow_html=True)

    st.markdown("")

    # —— 1) Temporel ——
    st.markdown('<p class="section-title">1 · Évolution temporelle — abonnements mobiles</p>', unsafe_allow_html=True)
    st.caption("Indicateur de pénétration mobile (pour 100 habitants) — vue chronologique")

    fig_time = px.line(
        filtered.sort_values("report_date"),
        x="report_date",
        y="mobile_subs_per_100",
        color="country_name",
        markers=False,
        labels={
            "report_date": "Date",
            "mobile_subs_per_100": "Abonnements mobiles / 100 hab.",
            "country_name": "Pays",
        },
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig_time = plot_layout(fig_time, 440)
    st.plotly_chart(fig_time, width="stretch")

    if rdc_mobile is not None and len(rdc_latest):
        st.markdown(
            f"""
            <div class="insight-box">
              <b>Focus RDC</b> — pénétration mobile la plus récente sur la sélection :
              <b>{rdc_mobile:.1f}</b> abonnements pour 100 habitants
              ({pd.to_datetime(rdc_latest['report_date'].iloc[0]).date()}).
              Écart à la moyenne des pairs : <b>{rdc_mobile - mobile_avg:+.1f}</b> pts.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("")

    # —— 2) Catégoriel ——
    st.markdown('<p class="section-title">2 · Comparaison catégorielle — Internet &amp; marché</p>', unsafe_allow_html=True)

    c_a, c_b = st.columns(2)
    snap = latest.sort_values("internet_users_pct", ascending=False)

    with c_a:
        fig_inet = px.bar(
            snap,
            x="country_name",
            y="internet_users_pct",
            color="internet_users_pct",
            color_continuous_scale=["#0B1F33", "#00A3A1", "#3DDCFF"],
            labels={"country_name": "Pays", "internet_users_pct": "% population en ligne"},
        )
        fig_inet.update_layout(showlegend=False, coloraxis_showscale=False)
        fig_inet = plot_layout(fig_inet, 400)
        st.plotly_chart(fig_inet, width="stretch")
        st.caption("Utilisateurs Internet (% de la population) — dernier point")

    with c_b:
        y_col = "arpu_usd" if snap["arpu_usd"].notna().any() else "fixed_broadband_per_100"
        y_label = "ARPU (USD)" if y_col == "arpu_usd" else "Broadband fixe / 100 hab."
        fig_mkt = px.bar(
            snap.sort_values(y_col, ascending=False),
            x="country_name",
            y=y_col,
            color=y_col,
            color_continuous_scale=["#0B1F33", "#FF8A3D", "#FFD166"],
            labels={"country_name": "Pays", y_col: y_label},
        )
        fig_mkt.update_layout(showlegend=False, coloraxis_showscale=False)
        fig_mkt = plot_layout(fig_mkt, 400)
        st.plotly_chart(fig_mkt, width="stretch")
        st.caption(f"{y_label} — dernier point disponible")

    # —— Table + insights ——
    st.markdown('<p class="section-title">3 · Tableau de bord pays (dernier snapshot)</p>', unsafe_allow_html=True)
    show_cols = [
        c for c in [
            "country_name", "region", "mobile_subs_per_100", "internet_users_pct",
            "fixed_broadband_per_100", "arpu_usd", "churn_rate_pct", "data_traffic_pb",
        ] if c in latest.columns
    ]
    st.dataframe(
        latest[show_cols].sort_values("mobile_subs_per_100", ascending=False).reset_index(drop=True),
        width="stretch",
        hide_index=True,
    )

    st.markdown(
        """
        <div class="insight-box" style="margin-top:1rem">
          <b>Insights décisionnels</b><br/>
          • <b>Temporel</b> : la trajectoire mobile révèle le rythme d’adoption — utile pour planifier
          couverture 4G/5G et investissements radio en RDC.<br/>
          • <b>Catégoriel</b> : l’écart Internet / ARPU entre pairs africains oriente les offres data
          et les campagnes d’inclusion numérique.<br/>
          • <b>Pipeline</b> : Bronze (Parquet/GCS) → Silver/Gold (BigQuery + dbt) → ce dashboard Streamlit.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("")
    st.caption(
        "Groupe Télécom — ISAMBO Elika Louis · LUKALI Bukasa Daniel · MAWEJA Navita Jelly  ·  "
        "UPC FASI Master Big Data Analytics 2026"
    )


if __name__ == "__main__":
    main()
