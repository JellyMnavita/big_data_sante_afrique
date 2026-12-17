"""
Génère :
  - docs/presentation-capstone.pptx
  - docs/rapport-projet-observatoire-sante-afrique.pdf
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

# Palette — teal santé / data (évite les clichés violet/cream)
NAVY = colors.Color(0.06, 0.18, 0.28)
TEAL = colors.Color(0.07, 0.45, 0.48)
TEAL_LIGHT = colors.Color(0.88, 0.95, 0.95)
SLATE = colors.Color(0.25, 0.30, 0.35)
WARM = colors.Color(0.93, 0.55, 0.18)
WHITE = colors.white
LIGHT_BG = colors.Color(0.97, 0.98, 0.98)

PPT_NAVY = RGBColor(0x10, 0x2E, 0x47)
PPT_TEAL = RGBColor(0x12, 0x73, 0x7A)
PPT_WARM = RGBColor(0xED, 0x8C, 0x2E)
PPT_SLATE = RGBColor(0x40, 0x4D, 0x59)
PPT_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PPT_LIGHT = RGBColor(0xE0, 0xF2, 0xF1)


def _set_run(run, size=18, bold=False, color=PPT_SLATE, font="Calibri"):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font


def _add_bg(slide, prs, color=PPT_NAVY):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def _accent_bar(slide, prs, y=Inches(0)):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, y, prs.slide_width, Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = PPT_TEAL
    bar.line.fill.background()


def _footer(slide, text="UPC FASI · Capstone Big Data 2026 · Observatoire Santé Afrique"):
    box = slide.shapes.add_textbox(Inches(0.5), Inches(7.0), Inches(12), Inches(0.3))
    p = box.text_frame.paragraphs[0]
    p.text = text
    _set_run(p.runs[0], size=10, color=PPT_SLATE)


def build_pptx(path: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # --- Slide 1: Title ---
    s = prs.slides.add_slide(blank)
    _add_bg(s, prs, PPT_NAVY)
    accent = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(5.8), prs.slide_width, Inches(1.7))
    accent.fill.solid()
    accent.fill.fore_color.rgb = PPT_TEAL
    accent.line.fill.background()

    t = s.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(11.5), Inches(1.2))
    p = t.text_frame.paragraphs[0]
    p.text = "OBSERVATOIRE SANTÉ AFRIQUE"
    _set_run(p.runs[0], size=36, bold=True, color=PPT_WHITE, font="Georgia")

    st = s.shapes.add_textbox(Inches(0.8), Inches(3.3), Inches(11), Inches(1))
    p = st.text_frame.paragraphs[0]
    p.text = "Plateforme Modern Data Stack de bout en bout\nSurveillance épidémiologique décisionnelle — focus RDC"
    _set_run(p.runs[0], size=18, color=PPT_LIGHT)

    ft = s.shapes.add_textbox(Inches(0.8), Inches(6.1), Inches(11), Inches(1))
    p = ft.text_frame.paragraphs[0]
    p.text = "UPC · Faculté des Sciences Informatiques · Master Big Data Analytics 2026\nCapstone / Examen pratique — Prof. Mukenze N.J."
    _set_run(p.runs[0], size=14, color=PPT_WHITE)

    # --- Slide 2: Agenda ---
    s = prs.slides.add_slide(blank)
    _accent_bar(s, prs)
    title = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12), Inches(0.6))
    p = title.text_frame.paragraphs[0]
    p.text = "Agenda"
    _set_run(p.runs[0], size=28, bold=True, color=PPT_NAVY, font="Georgia")

    items = [
        "1. Problématique & jeu de données",
        "2. Architecture Modern Data Stack (6 couches)",
        "3. Infrastructure as Code (Terraform + Docker)",
        "4. Ingestion & orchestration (Kestra)",
        "5. Data Warehouse & dbt (Star Schema)",
        "6. Dashboard BI & insights",
        "7. Reproductibilité, sécurité & démo",
    ]
    box = s.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(11), Inches(5))
    tf = box.text_frame
    for i, item in enumerate(items):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.text = item
        para.space_after = Pt(12)
        _set_run(para.runs[0], size=20, color=PPT_SLATE)
    _footer(s)

    # --- Slide 3: Problem ---
    s = prs.slides.add_slide(blank)
    _accent_bar(s, prs)
    title = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12), Inches(0.6))
    p = title.text_frame.paragraphs[0]
    p.text = "Problématique métier"
    _set_run(p.runs[0], size=28, bold=True, color=PPT_NAVY, font="Georgia")

    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.3), Inches(12), Inches(2.2))
    card.fill.solid()
    card.fill.fore_color.rgb = PPT_LIGHT
    card.line.fill.background()

    q = s.shapes.add_textbox(Inches(0.9), Inches(1.5), Inches(11.4), Inches(1.8))
    p = q.text_frame.paragraphs[0]
    p.text = (
        "Comment industrialiser les données ouvertes OWID pour fournir aux décideurs "
        "sanitaires en RDC des KPIs actualisables (vagues, mortalité, vaccination), "
        "comparés aux pays pairs africains — via une plateforme cloud reproductible ?"
    )
    _set_run(p.runs[0], size=18, color=PPT_NAVY)

    kpis = [
        ("KPI Temporel", "Nouveaux cas / jour\nDétection de vagues"),
        ("KPI Catégoriel", "Vaccination & décès\npar pays"),
        ("KPI Comparatif", "RDC vs pairs\n(Afrique centrale)"),
        ("Dataset", "OWID COVID-19\n≈ 429 000 lignes"),
    ]
    for i, (h, b) in enumerate(kpis):
        x = Inches(0.6 + i * 3.15)
        sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(3.9), Inches(3.0), Inches(2.3))
        sh.fill.solid()
        sh.fill.fore_color.rgb = PPT_NAVY if i < 3 else PPT_TEAL
        sh.line.fill.background()
        tb = s.shapes.add_textbox(x + Inches(0.15), Inches(4.1), Inches(2.7), Inches(2.0))
        tp = tb.text_frame.paragraphs[0]
        tp.text = h
        _set_run(tp.runs[0], size=14, bold=True, color=PPT_WARM)
        bp = tb.text_frame.add_paragraph()
        bp.text = b
        _set_run(bp.runs[0], size=14, color=PPT_WHITE)
    _footer(s)

    # --- Slide 4: Architecture ---
    s = prs.slides.add_slide(blank)
    _accent_bar(s, prs)
    title = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12), Inches(0.6))
    p = title.text_frame.paragraphs[0]
    p.text = "Architecture — 6 couches"
    _set_run(p.runs[0], size=28, bold=True, color=PPT_NAVY, font="Georgia")

    layers = [
        ("1. IaC", "Terraform\nDocker Compose"),
        ("2. Ingestion", "Python batch\nKestra DAG"),
        ("3. Lake", "GCS\nParquet Bronze"),
        ("4. DWH", "BigQuery\nPart. + Cluster"),
        ("5. dbt", "Star Schema\nTests qualité"),
        ("6. BI", "Streamlit\n≥ 2 visualisations"),
    ]
    for i, (h, b) in enumerate(layers):
        x = Inches(0.4 + i * 2.15)
        sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.5), Inches(2.0), Inches(2.8))
        sh.fill.solid()
        sh.fill.fore_color.rgb = PPT_TEAL if i % 2 == 0 else PPT_NAVY
        sh.line.fill.background()
        tb = s.shapes.add_textbox(x + Inches(0.1), Inches(1.7), Inches(1.8), Inches(2.4))
        tp = tb.text_frame.paragraphs[0]
        tp.alignment = PP_ALIGN.CENTER
        tp.text = h
        _set_run(tp.runs[0], size=14, bold=True, color=PPT_WARM)
        bp = tb.text_frame.add_paragraph()
        bp.alignment = PP_ALIGN.CENTER
        bp.text = b
        _set_run(bp.runs[0], size=13, color=PPT_WHITE)
        if i < 5:
            arr = s.shapes.add_textbox(x + Inches(1.85), Inches(2.5), Inches(0.4), Inches(0.4))
            ap = arr.text_frame.paragraphs[0]
            ap.text = "→"
            _set_run(ap.runs[0], size=20, bold=True, color=PPT_SLATE)

    flow = s.shapes.add_textbox(Inches(0.6), Inches(4.7), Inches(12), Inches(1.5))
    p = flow.text_frame.paragraphs[0]
    p.text = (
        "Flux : OWID CSV → Kestra → Parquet GCS (Bronze) → BigQuery raw → "
        "dbt staging / dims / facts (Gold) → Streamlit\n"
        "Medallion : Bronze (brut) → Silver (stg_) → Gold (fact_ / dim_)"
    )
    _set_run(p.runs[0], size=16, color=PPT_SLATE)
    _footer(s)

    # --- Slide 5: IaC ---
    s = prs.slides.add_slide(blank)
    _accent_bar(s, prs)
    title = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12), Inches(0.6))
    p = title.text_frame.paragraphs[0]
    p.text = "Infrastructure as Code & conteneurs"
    _set_run(p.runs[0], size=28, bold=True, color=PPT_NAVY, font="Georgia")

    left = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.3), Inches(6), Inches(4.8))
    left.fill.solid()
    left.fill.fore_color.rgb = PPT_LIGHT
    left.line.fill.background()
    tb = s.shapes.add_textbox(Inches(0.8), Inches(1.5), Inches(5.5), Inches(4.4))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "Terraform"
    _set_run(p.runs[0], size=20, bold=True, color=PPT_TEAL)
    for line in [
        "• Bucket GCS Data Lake (versioning + lifecycle)",
        "• Datasets BigQuery raw + analytics",
        "• Table owid_covid_raw",
        "  – partition DAY sur date",
        "  – clustering continent, iso_code",
        "• Activation APIs Storage / BigQuery",
        "• Outputs : bucket URL, table FQN",
    ]:
        para = tf.add_paragraph()
        para.text = line
        para.space_before = Pt(6)
        _set_run(para.runs[0], size=15, color=PPT_SLATE)

    right = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.3), Inches(6), Inches(4.8))
    right.fill.solid()
    right.fill.fore_color.rgb = PPT_NAVY
    right.line.fill.background()
    tb = s.shapes.add_textbox(Inches(7.1), Inches(1.5), Inches(5.5), Inches(4.4))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "Docker Compose"
    _set_run(p.runs[0], size=20, bold=True, color=PPT_WARM)
    for line in [
        "• Postgres (backend Kestra)",
        "• Kestra standalone (UI :8080)",
        "• Volumes flows + credentials",
        "• Makefile : make up / down / apply",
        "• Reproductible via git clone",
    ]:
        para = tf.add_paragraph()
        para.text = line
        para.space_before = Pt(8)
        _set_run(para.runs[0], size=15, color=PPT_WHITE)
    _footer(s)

    # --- Slide 6: Ingestion ---
    s = prs.slides.add_slide(blank)
    _accent_bar(s, prs)
    title = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12), Inches(0.6))
    p = title.text_frame.paragraphs[0]
    p.text = "Ingestion & orchestration"
    _set_run(p.runs[0], size=28, bold=True, color=PPT_NAVY, font="Georgia")

    steps = [
        ("1", "Download", "CSV OWID\n(+ miroirs)"),
        ("2", "Transform", "Typage\ncolonnes clés"),
        ("3", "Parquet", "Bronze local\n& GCS"),
        ("4", "BigQuery", "WRITE_TRUNCATE\nidempotent"),
        ("5", "dbt", "run + test\ndans le DAG"),
    ]
    for i, (n, h, b) in enumerate(steps):
        x = Inches(0.5 + i * 2.5)
        circ = s.shapes.add_shape(MSO_SHAPE.OVAL, x + Inches(0.7), Inches(1.5), Inches(0.7), Inches(0.7))
        circ.fill.solid()
        circ.fill.fore_color.rgb = PPT_TEAL
        circ.line.fill.background()
        nt = s.shapes.add_textbox(x + Inches(0.7), Inches(1.55), Inches(0.7), Inches(0.6))
        np_ = nt.text_frame.paragraphs[0]
        np_.alignment = PP_ALIGN.CENTER
        np_.text = n
        _set_run(np_.runs[0], size=18, bold=True, color=PPT_WHITE)

        ht = s.shapes.add_textbox(x, Inches(2.4), Inches(2.3), Inches(0.5))
        hp = ht.text_frame.paragraphs[0]
        hp.alignment = PP_ALIGN.CENTER
        hp.text = h
        _set_run(hp.runs[0], size=16, bold=True, color=PPT_NAVY)

        bt = s.shapes.add_textbox(x, Inches(2.9), Inches(2.3), Inches(1.2))
        bp = bt.text_frame.paragraphs[0]
        bp.alignment = PP_ALIGN.CENTER
        bp.text = b
        _set_run(bp.runs[0], size=13, color=PPT_SLATE)

    note = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(4.5), Inches(12.3), Inches(1.8))
    note.fill.solid()
    note.fill.fore_color.rgb = PPT_LIGHT
    note.line.fill.background()
    nb = s.shapes.add_textbox(Inches(0.8), Inches(4.7), Inches(11.7), Inches(1.5))
    p = nb.text_frame.paragraphs[0]
    p.text = "Kestra DAG (orchestration/kestra/ingest_owid_daily.yml)"
    _set_run(p.runs[0], size=16, bold=True, color=PPT_TEAL)
    p2 = nb.text_frame.add_paragraph()
    p2.text = (
        "Pipeline déclaratif : ingest Python → dbt run → dbt test. "
        "Trigger cron quotidien (désactivé par défaut). Mode --local-only pour démo sans GCP. "
        "Résultat validé : 429 435 lignes chargées."
    )
    _set_run(p2.runs[0], size=14, color=PPT_SLATE)
    _footer(s)

    # --- Slide 7: dbt ---
    s = prs.slides.add_slide(blank)
    _accent_bar(s, prs)
    title = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12), Inches(0.6))
    p = title.text_frame.paragraphs[0]
    p.text = "Analytics Engineering — dbt Star Schema"
    _set_run(p.runs[0], size=28, bold=True, color=PPT_NAVY, font="Georgia")

    models = [
        ("Silver", "stg_owid_covid", "Typage, flag agrégats OWID_*"),
        ("Dim", "dim_country", "Pays, pop, HDI, flag RDC"),
        ("Dim", "dim_date", "Calendrier (année, mois, week-end)"),
        ("Fact", "fact_epidemic_daily", "Grain pays×jour + mesures"),
        ("Mart", "mart_africa_kpis", "Snapshots & tendances Afrique"),
    ]
    for i, (tag, name, desc) in enumerate(models):
        y = Inches(1.2 + i * 0.9)
        tag_sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), y, Inches(1.5), Inches(0.7))
        tag_sh.fill.solid()
        tag_sh.fill.fore_color.rgb = PPT_TEAL if tag != "Fact" else PPT_WARM
        tag_sh.line.fill.background()
        tt = s.shapes.add_textbox(Inches(0.5), y + Inches(0.15), Inches(1.5), Inches(0.5))
        tp = tt.text_frame.paragraphs[0]
        tp.alignment = PP_ALIGN.CENTER
        tp.text = tag
        _set_run(tp.runs[0], size=12, bold=True, color=PPT_WHITE)

        nt = s.shapes.add_textbox(Inches(2.3), y + Inches(0.05), Inches(5), Inches(0.6))
        np_ = nt.text_frame.paragraphs[0]
        np_.text = name
        _set_run(np_.runs[0], size=16, bold=True, color=PPT_NAVY)
        dt = s.shapes.add_textbox(Inches(7.5), y + Inches(0.05), Inches(5), Inches(0.6))
        dp = dt.text_frame.paragraphs[0]
        dp.text = desc
        _set_run(dp.runs[0], size=14, color=PPT_SLATE)
    _footer(s)

    # --- Slide 8: Optimisation ---
    s = prs.slides.add_slide(blank)
    _accent_bar(s, prs)
    title = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12), Inches(0.6))
    p = title.text_frame.paragraphs[0]
    p.text = "Optimisation BigQuery & qualité"
    _set_run(p.runs[0], size=28, bold=True, color=PPT_NAVY, font="Georgia")

    cards = [
        ("Partitionnement", "DAY sur date / report_date\n→ prune des scans temporels\npour les dashboards"),
        ("Clustering", "continent + iso_code\n→ accélère filtres Afrique\net focus RDC (COD)"),
        ("Tests dbt", "unique, not_null,\nrelationships dims↔faits\n+ assert_rdc_present"),
    ]
    for i, (h, b) in enumerate(cards):
        x = Inches(0.5 + i * 4.2)
        sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.5), Inches(4.0), Inches(4.0))
        sh.fill.solid()
        sh.fill.fore_color.rgb = PPT_NAVY
        sh.line.fill.background()
        tb = s.shapes.add_textbox(x + Inches(0.3), Inches(1.9), Inches(3.4), Inches(3.3))
        tp = tb.text_frame.paragraphs[0]
        tp.text = h
        _set_run(tp.runs[0], size=18, bold=True, color=PPT_WARM)
        bp = tb.text_frame.add_paragraph()
        bp.text = b
        bp.space_before = Pt(16)
        _set_run(bp.runs[0], size=15, color=PPT_WHITE)
    _footer(s)

    # --- Slide 9: Dashboard ---
    s = prs.slides.add_slide(blank)
    _accent_bar(s, prs)
    title = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12), Inches(0.6))
    p = title.text_frame.paragraphs[0]
    p.text = "Dashboard BI — Streamlit"
    _set_run(p.runs[0], size=28, bold=True, color=PPT_NAVY, font="Georgia")

    left = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.3), Inches(6), Inches(4.8))
    left.fill.solid()
    left.fill.fore_color.rgb = PPT_TEAL
    left.line.fill.background()
    tb = s.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(5.5), Inches(4.2))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "1. Visualisation chronologique"
    _set_run(p.runs[0], size=18, bold=True, color=PPT_WHITE)
    for line in [
        "• Courbes des nouveaux cas par pays",
        "• Filtres période + multi-pays",
        "• Highlight pic RDC",
        "• Usage : alerte vagues / stocks",
    ]:
        para = tf.add_paragraph()
        para.text = line
        para.space_before = Pt(10)
        _set_run(para.runs[0], size=15, color=PPT_WHITE)

    right = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.3), Inches(6), Inches(4.8))
    right.fill.solid()
    right.fill.fore_color.rgb = PPT_NAVY
    right.line.fill.background()
    tb = s.shapes.add_textbox(Inches(7.1), Inches(1.6), Inches(5.5), Inches(4.2))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "2. Visualisation catégorielle"
    _set_run(p.runs[0], size=18, bold=True, color=PPT_WARM)
    for line in [
        "• Couverture vaccinale (≥ 1 dose)",
        "• Décès pour 1 million d’hab.",
        "• Comparaison pays sélectionnés",
        "• Usage : priorisation campagnes",
    ]:
        para = tf.add_paragraph()
        para.text = line
        para.space_before = Pt(10)
        _set_run(para.runs[0], size=15, color=PPT_WHITE)
    _footer(s)

    # --- Slide 10: Repo & demo ---
    s = prs.slides.add_slide(blank)
    _accent_bar(s, prs)
    title = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12), Inches(0.6))
    p = title.text_frame.paragraphs[0]
    p.text = "Reproductibilité & démo"
    _set_run(p.runs[0], size=28, bold=True, color=PPT_NAVY, font="Georgia")

    cmds = (
        "git clone … && cd big_data_sante_afrique\n"
        "copy .env.example .env   # + credentials/gcp-sa.json\n"
        "terraform -chdir=terraform apply\n"
        "python -m orchestration.ingest_owid\n"
        "cd dbt && dbt deps && dbt run && dbt test\n"
        "streamlit run dashboard/app.py"
    )
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.2), Inches(12.3), Inches(3.5))
    card.fill.solid()
    card.fill.fore_color.rgb = PPT_NAVY
    card.line.fill.background()
    tb = s.shapes.add_textbox(Inches(0.8), Inches(1.4), Inches(11.7), Inches(3.1))
    p = tb.text_frame.paragraphs[0]
    p.text = cmds
    _set_run(p.runs[0], size=15, color=PPT_LIGHT, font="Consolas")

    sec = s.shapes.add_textbox(Inches(0.6), Inches(5.0), Inches(12), Inches(1.5))
    p = sec.text_frame.paragraphs[0]
    p.text = (
        "Sécurité : .env + clés SA gitignorés · .env.example fourni · CI GitHub Actions\n"
        "Bonus : Makefile, workflow CI, fallback multi-miroirs OWID"
    )
    _set_run(p.runs[0], size=15, color=PPT_SLATE)
    _footer(s)

    # --- Slide 11: Closing ---
    s = prs.slides.add_slide(blank)
    _add_bg(s, prs, PPT_NAVY)
    t = s.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.5), Inches(1))
    p = t.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.text = "Merci — Questions ?"
    _set_run(p.runs[0], size=40, bold=True, color=PPT_WHITE, font="Georgia")

    st = s.shapes.add_textbox(Inches(0.8), Inches(3.5), Inches(11.5), Inches(1.5))
    p = st.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.text = (
        "Observatoire Santé Afrique · Capstone Big Data UPC 2026\n"
        "Code · Terraform · Kestra · dbt · BigQuery · Streamlit"
    )
    _set_run(p.runs[0], size=16, color=PPT_LIGHT)

    path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(path))
    print(f"PPTX écrit : {path}")


def _pdf_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="CoverTitle",
            fontName="Helvetica-Bold",
            fontSize=26,
            leading=32,
            textColor=WHITE,
            alignment=TA_CENTER,
            spaceAfter=12,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CoverSub",
            fontName="Helvetica",
            fontSize=12,
            leading=16,
            textColor=TEAL_LIGHT,
            alignment=TA_CENTER,
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            name="H1Custom",
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=NAVY,
            spaceBefore=16,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="H2Custom",
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=15,
            textColor=TEAL,
            spaceBefore=10,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodyJust",
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=SLATE,
            alignment=TA_JUSTIFY,
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodyLeft",
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=SLATE,
            alignment=TA_LEFT,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Caption",
            fontName="Helvetica-Oblique",
            fontSize=8,
            leading=10,
            textColor=SLATE,
            alignment=TA_CENTER,
            spaceBefore=4,
            spaceAfter=10,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Footer",
            fontName="Helvetica",
            fontSize=8,
            textColor=SLATE,
            alignment=TA_CENTER,
        )
    )
    return styles


def _header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(TEAL)
    canvas.rect(0, A4[1] - 8 * mm, A4[0], 8 * mm, fill=1, stroke=0)
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, A4[0], 12 * mm, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(15 * mm, 4.5 * mm, "Observatoire Santé Afrique — Rapport technique Capstone UPC 2026")
    canvas.drawRightString(A4[0] - 15 * mm, 4.5 * mm, f"Page {doc.page}")
    canvas.restoreState()


def _cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, A4[0], A4[1], fill=1, stroke=0)
    canvas.setFillColor(TEAL)
    canvas.rect(0, 0, A4[0], 45 * mm, fill=1, stroke=0)
    canvas.setFillColor(WARM)
    canvas.rect(0, 45 * mm, A4[0], 3 * mm, fill=1, stroke=0)
    canvas.restoreState()


def build_pdf(path: Path) -> None:
    styles = _pdf_styles()
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="Observatoire Santé Afrique — Rapport Capstone",
        author="UPC FASI Master Big Data Analytics",
    )

    story = []

    # Cover content (drawn over navy via onFirstPage)
    story.append(Spacer(1, 55 * mm))
    story.append(Paragraph("OBSERVATOIRE SANTÉ AFRIQUE", styles["CoverTitle"]))
    story.append(Spacer(1, 6 * mm))
    story.append(
        Paragraph(
            "Rapport technique du Capstone Big Data &amp; Data Engineering",
            styles["CoverSub"],
        )
    )
    story.append(
        Paragraph(
            "Plateforme Modern Data Stack de bout en bout<br/>Surveillance épidémiologique — focus République Démocratique du Congo",
            styles["CoverSub"],
        )
    )
    story.append(Spacer(1, 20 * mm))
    story.append(
        Paragraph(
            "Université Protestante au Congo (UPC)<br/>Faculté des Sciences Informatiques — Master Big Data Analytics 2026<br/>Titulaire : Professeur Mukenze N.J.",
            styles["CoverSub"],
        )
    )
    story.append(Spacer(1, 25 * mm))
    story.append(
        Paragraph(
            "Dataset : Our World in Data — COVID-19 (hors NYC TLC Taxi)<br/>Stack : Terraform · Docker · Kestra · GCS · BigQuery · dbt · Streamlit",
            styles["CoverSub"],
        )
    )
    story.append(PageBreak())

    # TOC-like overview
    story.append(Paragraph("1. Vision et objectifs", styles["H1Custom"]))
    story.append(
        Paragraph(
            "Ce projet constitue l’examen pratique du cours de Big Data Analytics. "
            "Il abandonne les scripts isolés au profit d’une <b>plateforme de données de production</b> "
            "conforme à la Modern Data Stack : Infrastructure as Code, conteneurisation, ingestion "
            "résiliente, Data Lake colonnaire, Data Warehouse optimisé, transformations formelles dbt "
            "et restitution décisionnelle.",
            styles["BodyJust"],
        )
    )
    story.append(
        Paragraph(
            "<b>Objectif métier.</b> Industrialiser les données ouvertes OWID pour offrir aux décideurs "
            "sanitaires en RDC une vue actualisable sur les vagues épidémiques, la mortalité et la "
            "couverture vaccinale, avec benchmarking des pays pairs africains.",
            styles["BodyJust"],
        )
    )

    story.append(Paragraph("2. Problématique et jeu de données", styles["H1Custom"]))
    story.append(Paragraph("2.1 Question centrale", styles["H2Custom"]))
    story.append(
        Paragraph(
            "Comment construire une plateforme cloud reproductible qui transforme le flux quotidien "
            "Our World in Data en indicateurs actionnables (KPIs temporels et catégoriels) pour la "
            "santé publique en Afrique, avec un focus explicite sur la RDC ?",
            styles["BodyJust"],
        )
    )

    story.append(Paragraph("2.2 KPIs cibles", styles["H2Custom"]))
    kpi_data = [
        [Paragraph("<b>KPI</b>", styles["BodyLeft"]), Paragraph("<b>Type</b>", styles["BodyLeft"]), Paragraph("<b>Usage</b>", styles["BodyLeft"])],
        ["Nouveaux cas / jour (lissé)", "Temporel", "Alerte vagues / capacité hospitalière"],
        ["Décès cumulés & pour 1M hab.", "Catégoriel", "Priorisation géographique"],
        ["Couverture vaccinale (1 dose / complète)", "Catégoriel", "Campagnes de rattrapage"],
        ["Taux de létalité (CFR)", "Catégoriel", "Gravité relative"],
        ["RDC vs pairs (Rwanda, Ouganda…)", "Comparatif", "Benchmarking régional"],
    ]
    t = Table(kpi_data, colWidths=[7 * cm, 3.5 * cm, 6 * cm])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), TEAL),
                ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
                ("BACKGROUND", (0, 1), (-1, -1), TEAL_LIGHT),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("TEXTCOLOR", (0, 1), (-1, -1), SLATE),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.Color(0.7, 0.8, 0.8)),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(t)
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("2.3 Dataset — conformité à la règle d’exclusion", styles["H2Custom"]))
    story.append(
        Paragraph(
            "Le jeu officiel des taxis new-yorkais (NYC TLC) est <b>formellement exclu</b>. "
            "Le projet utilise <b>Our World in Data — COVID-19</b> : "
            "volume &gt; 400 000 lignes, dimension temporelle (<i>date</i>), "
            "variables catégorielles (<i>continent</i>, <i>location</i>, <i>iso_code</i>) et "
            "quantitatives (cas, décès, vaccinations, population, HDI…). "
            "Domaine encouragé : <b>santé</b>, cas d’usage stratégique RDC / Afrique. "
            "Licence : CC BY 4.0.",
            styles["BodyJust"],
        )
    )
    story.append(
        Paragraph(
            "Ingestion validée en environnement de développement : <b>429 435 lignes</b> "
            "après nettoyage, dont ≈ 95 000 observations africaines (58 pays) avec présence de la RDC (COD).",
            styles["BodyJust"],
        )
    )

    story.append(Paragraph("3. Architecture technique", styles["H1Custom"]))
    story.append(
        Paragraph(
            "Le pipeline respecte l’architecture cible en couches de la Modern Data Stack :",
            styles["BodyJust"],
        )
    )
    arch = [
        [Paragraph("<b>#</b>", styles["BodyLeft"]), Paragraph("<b>Couche</b>", styles["BodyLeft"]), Paragraph("<b>Technologie</b>", styles["BodyLeft"]), Paragraph("<b>Rôle</b>", styles["BodyLeft"])],
        ["1", "IaC & environnement", "Terraform + Docker Compose", "Provisionnement Cloud + Kestra local"],
        ["2", "Ingestion & orchestration", "Python + Kestra", "DAG idempotent batch"],
        ["3", "Data Lake", "GCS Parquet", "Bronze brut colonnaire"],
        ["4", "Data Warehouse", "BigQuery", "Raw + analytics, partition/cluster"],
        ["5", "Analytics Engineering", "dbt-bigquery", "Star Schema + tests"],
        ["6", "Restitution BI", "Streamlit", "Dashboard interactif ≥ 2 viz"],
    ]
    t = Table(arch, colWidths=[1.2 * cm, 4.2 * cm, 5 * cm, 6.1 * cm])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
                ("BACKGROUND", (0, 1), (-1, -1), LIGHT_BG),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("TEXTCOLOR", (0, 1), (-1, -1), SLATE),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.Color(0.75, 0.78, 0.8)),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LIGHT_BG, TEAL_LIGHT]),
            ]
        )
    )
    story.append(t)
    story.append(Paragraph("Tableau 1 — Couches logiques de la plateforme", styles["Caption"]))

    story.append(
        Paragraph(
            "<b>Flux medallion.</b> Bronze (Parquet GCS) → Silver (<i>stg_owid_covid</i>) → "
            "Gold (<i>dim_*</i>, <i>fact_epidemic_daily</i>, <i>mart_africa_kpis</i>).",
            styles["BodyJust"],
        )
    )

    story.append(Paragraph("4. Infrastructure as Code", styles["H1Custom"]))
    story.append(
        Paragraph(
            "Le dossier <b>terraform/</b> provisionne de façon déclarative : un bucket GCS "
            "(versioning, lifecycle Nearline à 90 jours, préfixes <i>bronze/</i> et <i>landing/</i>), "
            "deux datasets BigQuery (<i>sante_afrique_raw</i>, <i>sante_afrique_analytics</i>), "
            "et la table <i>owid_covid_raw</i> avec <b>partitionnement temporel DAY</b> sur <i>date</i> "
            "et <b>clustering</b> sur <i>continent</i>, <i>iso_code</i>. "
            "Les APIs Storage, BigQuery et IAM sont activées automatiquement. "
            "Les outputs exposent l’URL <i>gs://</i> et le nom qualifié de la table.",
            styles["BodyJust"],
        )
    )
    story.append(
        Paragraph(
            "<b>Conteneurisation.</b> <i>docker-compose.yml</i> démarre Postgres + Kestra "
            "(UI http://localhost:8080), monte les flows, le code d’orchestration et les credentials "
            "en lecture seule. Un <b>Makefile</b> automatise <i>up</i>, <i>apply</i>, <i>ingest</i>, "
            "<i>dbt-run</i>, <i>dashboard</i>.",
            styles["BodyJust"],
        )
    )

    story.append(Paragraph("5. Ingestion et orchestration", styles["H1Custom"]))
    story.append(
        Paragraph(
            "Le module <b>orchestration/ingest_owid.py</b> réalise un pipeline batch idempotent : "
            "téléchargement multi-miroirs (GitHub raw OWID + site officiel), typage des colonnes alignées "
            "sur le schéma Terraform, écriture Parquet local, upload GCS (<i>bronze/…/latest/</i>), "
            "puis chargement BigQuery en <b>WRITE_TRUNCATE</b>. "
            "Le mode <i>--local-only</i> et un fallback synthétique permettent de développer hors Cloud. "
            "Le flow Kestra <i>ingest_owid_daily.yml</i> enchaîne ingestion + <i>dbt run</i> + <i>dbt test</i>, "
            "avec un trigger cron quotidien (désactivé par défaut).",
            styles["BodyJust"],
        )
    )

    story.append(Paragraph("6. Data Warehouse et optimisation", styles["H1Custom"]))
    story.append(
        Paragraph(
            "Les dashboards filtrent presque toujours une fenêtre de dates et un sous-ensemble de pays "
            "africains. D’où le choix conjoint :",
            styles["BodyJust"],
        )
    )
    story.append(
        ListFlowable(
            [
                ListItem(Paragraph("<b>Partitionnement</b> sur la date → élimination de partitions hors période.", styles["BodyLeft"])),
                ListItem(Paragraph("<b>Clustering</b> continent + iso_code → réduction du volume scanné pour Afrique / RDC.", styles["BodyLeft"])),
            ],
            bulletType="bullet",
            start="•",
        )
    )
    story.append(
        Paragraph(
            "Ces optimisations sont appliquées à la table raw (Terraform) et à "
            "<i>fact_epidemic_daily</i> (config dbt <i>partition_by</i> / <i>cluster_by</i>).",
            styles["BodyJust"],
        )
    )

    story.append(Paragraph("7. Transformations dbt et qualité", styles["H1Custom"]))
    story.append(
        Paragraph(
            "Le projet dbt <b>sante_afrique</b> matérialise un schéma en étoile :",
            styles["BodyJust"],
        )
    )
    dbt_rows = [
        [Paragraph("<b>Modèle</b>", styles["BodyLeft"]), Paragraph("<b>Rôle</b>", styles["BodyLeft"])],
        ["stg_owid_covid", "Silver — typage, flag is_aggregate (OWID_*)"],
        ["dim_country", "Dimension pays (pop, HDI, is_rdc, is_africa)"],
        ["dim_date", "Dimension calendaire"],
        ["fact_epidemic_daily", "Faits grain pays×jour + CFR, couverture vaccinale"],
        ["mart_africa_kpis", "Mart décisionnel snapshots + tendances mensuelles"],
    ]
    t = Table(dbt_rows, colWidths=[5 * cm, 11.5 * cm])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), TEAL),
                ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LIGHT_BG, TEAL_LIGHT]),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("TEXTCOLOR", (0, 1), (-1, -1), SLATE),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.Color(0.7, 0.8, 0.8)),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(t)
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "Tests automatisés : <i>unique</i>, <i>not_null</i>, <i>relationships</i> (faits → dimensions), "
            "et test SQL custom <i>assert_rdc_present</i> garantissant la présence de l’iso COD. "
            "La documentation / lineage se génère via <i>dbt docs</i>.",
            styles["BodyJust"],
        )
    )

    story.append(Paragraph("8. Dashboard décisionnel", styles["H1Custom"]))
    story.append(
        Paragraph(
            "L’application Streamlit (<b>dashboard/app.py</b>) se connecte à BigQuery (couche Gold) "
            "ou bascule automatiquement sur le Parquet local. Elle expose :",
            styles["BodyJust"],
        )
    )
    story.append(
        ListFlowable(
            [
                ListItem(Paragraph("<b>Visualisation chronologique</b> : évolution des nouveaux cas par pays (Plotly).", styles["BodyLeft"])),
                ListItem(Paragraph("<b>Visualisation catégorielle</b> : couverture vaccinale et mortalité / million.", styles["BodyLeft"])),
                ListItem(Paragraph("Filtres interactifs pays + période, cartes KPI, insights RDC vs pairs.", styles["BodyLeft"])),
            ],
            bulletType="bullet",
            start="•",
        )
    )
    story.append(
        Paragraph(
            "<b>Insights typiques.</b> Les vagues sont asynchrones entre Afrique centrale et australe "
            "(planification des stocks). Les écarts de couverture vaccinale entre pairs régionaux "
            "mettent en évidence des leviers de rattrapage pour les campagnes de santé publique.",
            styles["BodyJust"],
        )
    )

    story.append(Paragraph("9. Structure du dépôt et reproductibilité", styles["H1Custom"]))
    story.append(
        Paragraph(
            "L’arborescence suit le guide d’examen : <i>terraform/</i>, <i>orchestration/</i>, "
            "<i>dbt/</i>, <i>dashboard/</i>, <i>docs/</i>, <i>config/</i>, <i>.github/workflows/</i>, "
            "<i>docker-compose.yml</i>, <i>Makefile</i>, <i>.env.example</i>, <i>README.md</i>. "
            "Aucun secret n’est versionné (.env, clés JSON exclus). "
            "La CI vérifie l’arborescence obligatoire et la syntaxe Python. "
            "Un clone vierge + credentials GCP suffit à reproduire : "
            "<i>terraform apply</i> → ingest → dbt → Streamlit.",
            styles["BodyJust"],
        )
    )

    story.append(Paragraph("10. Couverture du barème", styles["H1Custom"]))
    bareme = [
        [Paragraph("<b>Critère</b>", styles["BodyLeft"]), Paragraph("<b>Pts</b>", styles["BodyLeft"]), Paragraph("<b>Couverture projet</b>", styles["BodyLeft"])],
        ["Problématique & dataset", "2", "Santé / Afrique / OWID (hors NYC Taxi)"],
        ["Cloud & IaC", "3", "Terraform GCS + BigQuery"],
        ["Ingestion & orchestration", "4", "Python + DAG Kestra idempotent"],
        ["DWH & optimisation", "3", "Partition ET clustering justifiés"],
        ["dbt & qualité", "3", "Star Schema + tests + RDC"],
        ["Dashboard BI", "2", "Streamlit ≥ 2 viz (temps + catégorie)"],
        ["Reproductibilité", "3", "README, .env.example, CI, Makefile"],
        ["Bonus", "+2", "GitHub Actions + Makefile"],
    ]
    t = Table(bareme, colWidths=[5 * cm, 1.5 * cm, 10 * cm])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LIGHT_BG, TEAL_LIGHT]),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("TEXTCOLOR", (0, 1), (-1, -1), SLATE),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.Color(0.7, 0.75, 0.78)),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    story.append(t)
    story.append(Paragraph("Tableau 2 — Alignement sur la grille officielle (/20 + bonus)", styles["Caption"]))

    story.append(Paragraph("11. Guide de démarrage rapide", styles["H1Custom"]))
    story.append(
        Paragraph(
            "1. Cloner le dépôt GitHub · 2. Copier <i>.env.example</i> → <i>.env</i> et placer "
            "<i>credentials/gcp-sa.json</i> · 3. <i>terraform apply</i> · 4. "
            "<i>python -m orchestration.ingest_owid</i> · 5. <i>dbt deps && dbt run && dbt test</i> · "
            "6. <i>streamlit run dashboard/app.py</i> · Démo hors Cloud : "
            "<i>python -m orchestration.ingest_owid --local-only</i> puis Streamlit.",
            styles["BodyJust"],
        )
    )

    story.append(Paragraph("12. Conclusion", styles["H1Custom"]))
    story.append(
        Paragraph(
            "L’Observatoire Santé Afrique démontre une maîtrise de bout en bout de la Modern Data Stack "
            "appliquée à un cas d’usage stratégique pour la RDC. La plateforme est conteneurisée, "
            "provisionnée par IaC, orchestrée, testée, documentée et visualisable — prête pour une "
            "soutenance screencast et une évaluation par les pairs.",
            styles["BodyJust"],
        )
    )
    story.append(Spacer(1, 8 * mm))
    story.append(HRFlowable(width="100%", thickness=1.5, color=TEAL, spaceAfter=6))
    story.append(
        Paragraph(
            "Documents associés : README.md · docs/fiche-cadrage.md · docs/architecture.md · "
            "docs/presentation-capstone.pptx · docs/plan-screencast.md",
            styles["BodyLeft"],
        )
    )

    def first_page(canvas, doc_):
        _cover(canvas, doc_)
        # title text is in story; page number not needed on cover

    def later_pages(canvas, doc_):
        _header_footer(canvas, doc_)

    path.parent.mkdir(parents=True, exist_ok=True)
    doc.build(story, onFirstPage=first_page, onLaterPages=later_pages)
    print(f"PDF écrit : {path}")


if __name__ == "__main__":
    build_pptx(DOCS / "presentation-capstone.pptx")
    build_pdf(DOCS / "rapport-projet-observatoire-sante-afrique.pdf")
