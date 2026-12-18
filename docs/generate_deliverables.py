"""Génère presentation-capstone.pptx + rapport-projet-telecom-afrique.pdf (Télécom)."""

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
from reportlab.platypus import HRFlowable, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

DOCS = Path(__file__).resolve().parent
NAVY = colors.Color(0.04, 0.12, 0.20)
TEAL = colors.Color(0.0, 0.64, 0.63)
TEAL_L = colors.Color(0.88, 0.96, 0.96)
SLATE = colors.Color(0.25, 0.30, 0.35)
WARM = colors.Color(1.0, 0.54, 0.24)
WHITE = colors.white
LIGHT = colors.Color(0.96, 0.97, 0.98)

PN, PT, PW, PS, PWh, PL = (
    RGBColor(0x0B, 0x1F, 0x33),
    RGBColor(0x00, 0xA3, 0xA1),
    RGBColor(0xFF, 0x8A, 0x3D),
    RGBColor(0x40, 0x4D, 0x59),
    RGBColor(0xFF, 0xFF, 0xFF),
    RGBColor(0xE0, 0xF7, 0xF6),
)


def _run(p, size=18, bold=False, color=PS, font="Calibri"):
    r = p.runs[0]
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    r.font.name = font


def _bg(slide, prs, c=PN):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    s.fill.solid()
    s.fill.fore_color.rgb = c
    s.line.fill.background()


def _bar(slide, prs):
    b = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.12))
    b.fill.solid()
    b.fill.fore_color.rgb = PT
    b.line.fill.background()


def _footer(slide):
    t = slide.shapes.add_textbox(Inches(0.5), Inches(7.0), Inches(12), Inches(0.3))
    p = t.text_frame.paragraphs[0]
    p.text = "UPC FASI · Capstone Big Data 2026 · Télécom Afrique · ISAMBO · LUKALI · MAWEJA"
    _run(p, 10, color=PS)


def build_pptx(path: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # 1 title
    s = prs.slides.add_slide(blank)
    _bg(s, prs)
    accent = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(5.8), prs.slide_width, Inches(1.7))
    accent.fill.solid()
    accent.fill.fore_color.rgb = PT
    accent.line.fill.background()
    t = s.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.5), Inches(1.2))
    p = t.text_frame.paragraphs[0]
    p.text = "TÉLÉCOM AFRIQUE"
    _run(p, 40, True, PWh, "Georgia")
    st = s.shapes.add_textbox(Inches(0.8), Inches(3.2), Inches(11), Inches(1.2))
    p = st.text_frame.paragraphs[0]
    p.text = "Modern Data Stack — pénétration mobile, Internet & marché\nFocus RDC · Domaine groupe TÉLÉCOM"
    _run(p, 18, color=PL)
    ft = s.shapes.add_textbox(Inches(0.8), Inches(6.05), Inches(11.5), Inches(1.2))
    p = ft.text_frame.paragraphs[0]
    p.text = "ISAMBO Elika Louis · LUKALI Bukasa Daniel · MAWEJA Navita Jelly\nUPC FASI Master Big Data Analytics 2026"
    _run(p, 14, color=PWh)

    # 2 agenda
    s = prs.slides.add_slide(blank)
    _bar(s, prs)
    title = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12), Inches(0.6))
    p = title.text_frame.paragraphs[0]
    p.text = "Agenda"
    _run(p, 28, True, PN, "Georgia")
    box = s.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(11), Inches(5))
    tf = box.text_frame
    for i, item in enumerate([
        "1. Problématique Télécom & dataset",
        "2. Architecture Modern Data Stack",
        "3. Terraform + Docker / Kestra",
        "4. Ingestion & BigQuery (partition + clustering)",
        "5. dbt Star Schema + tests",
        "6. Dashboard Streamlit & insights RDC",
        "7. Reproductibilité & démonstration",
    ]):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.text = item
        para.space_after = Pt(12)
        _run(para, 20, color=PS)
    _footer(s)

    # 3 problem
    s = prs.slides.add_slide(blank)
    _bar(s, prs)
    title = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12), Inches(0.6))
    p = title.text_frame.paragraphs[0]
    p.text = "Problématique métier — Télécom"
    _run(p, 28, True, PN, "Georgia")
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.3), Inches(12), Inches(2.0))
    card.fill.solid()
    card.fill.fore_color.rgb = PL
    card.line.fill.background()
    q = s.shapes.add_textbox(Inches(0.9), Inches(1.5), Inches(11.4), Inches(1.6))
    p = q.text_frame.paragraphs[0]
    p.text = (
        "Comment industrialiser les indicateurs ICT (mobile, Internet, marché) "
        "pour guider les investissements numériques en RDC vs pays pairs africains ?"
    )
    _run(p, 18, color=PN)
    for i, (h, b) in enumerate([
        ("KPI Temporel", "Mobile / 100 hab.\nAdoption réseau"),
        ("KPI Catégoriel", "Internet % & ARPU\npar pays"),
        ("KPI Comparatif", "RDC vs pairs\nrégionaux"),
        ("Dataset", "World Bank ICT\n+ KPIs marché"),
    ]):
        x = Inches(0.6 + i * 3.15)
        sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(3.7), Inches(3.0), Inches(2.4))
        sh.fill.solid()
        sh.fill.fore_color.rgb = PN if i < 3 else PT
        sh.line.fill.background()
        tb = s.shapes.add_textbox(x + Inches(0.15), Inches(3.95), Inches(2.7), Inches(2.0))
        tp = tb.text_frame.paragraphs[0]
        tp.text = h
        _run(tp, 14, True, PW)
        bp = tb.text_frame.add_paragraph()
        bp.text = b
        _run(bp, 14, color=PWh)
    _footer(s)

    # 4 architecture
    s = prs.slides.add_slide(blank)
    _bar(s, prs)
    title = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12), Inches(0.6))
    p = title.text_frame.paragraphs[0]
    p.text = "Architecture — 6 couches"
    _run(p, 28, True, PN, "Georgia")
    layers = [
        ("1. IaC", "Terraform\nDocker"),
        ("2. Ingest", "Python\nKestra"),
        ("3. Lake", "GCS\nParquet"),
        ("4. DWH", "BigQuery\nPart+Cluster"),
        ("5. dbt", "Star Schema\nTests"),
        ("6. BI", "Streamlit\n≥ 2 viz"),
    ]
    for i, (h, b) in enumerate(layers):
        x = Inches(0.4 + i * 2.15)
        sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.5), Inches(2.0), Inches(2.8))
        sh.fill.solid()
        sh.fill.fore_color.rgb = PT if i % 2 == 0 else PN
        sh.line.fill.background()
        tb = s.shapes.add_textbox(x + Inches(0.1), Inches(1.7), Inches(1.8), Inches(2.4))
        tp = tb.text_frame.paragraphs[0]
        tp.alignment = PP_ALIGN.CENTER
        tp.text = h
        _run(tp, 13, True, PW)
        bp = tb.text_frame.add_paragraph()
        bp.alignment = PP_ALIGN.CENTER
        bp.text = b
        _run(bp, 12, color=PWh)
    flow = s.shapes.add_textbox(Inches(0.6), Inches(4.7), Inches(12), Inches(1.5))
    p = flow.text_frame.paragraphs[0]
    p.text = (
        "Flux : World Bank ICT → Kestra → GCS Bronze → BigQuery raw → "
        "dbt (stg / dim / fact_telecom_monthly) → Streamlit\n"
        "Partition report_date · Clustering region, iso_code"
    )
    _run(p, 15, color=PS)
    _footer(s)

    # 5 stack detail
    s = prs.slides.add_slide(blank)
    _bar(s, prs)
    title = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12), Inches(0.6))
    p = title.text_frame.paragraphs[0]
    p.text = "Pipeline & modèles dbt"
    _run(p, 28, True, PN, "Georgia")
    for i, (tag, name, desc) in enumerate([
        ("Silver", "stg_telecom_indicators", "Typage indicateurs ICT"),
        ("Dim", "dim_country", "Pays, région, flag RDC"),
        ("Dim", "dim_date", "Calendrier"),
        ("Fact", "fact_telecom_monthly", "Grain pays×mois + gap mobile/Internet"),
        ("Mart", "mart_telecom_kpis", "Snapshots & tendances"),
    ]):
        y = Inches(1.2 + i * 0.95)
        tag_sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), y, Inches(1.5), Inches(0.7))
        tag_sh.fill.solid()
        tag_sh.fill.fore_color.rgb = PT if tag != "Fact" else PW
        tag_sh.line.fill.background()
        tt = s.shapes.add_textbox(Inches(0.5), y + Inches(0.15), Inches(1.5), Inches(0.5))
        tp = tt.text_frame.paragraphs[0]
        tp.alignment = PP_ALIGN.CENTER
        tp.text = tag
        _run(tp, 12, True, PWh if tag != "Fact" else PN)
        nt = s.shapes.add_textbox(Inches(2.3), y + Inches(0.1), Inches(5), Inches(0.5))
        np_ = nt.text_frame.paragraphs[0]
        np_.text = name
        _run(np_, 16, True, PN)
        dt = s.shapes.add_textbox(Inches(7.5), y + Inches(0.1), Inches(5), Inches(0.5))
        dp = dt.text_frame.paragraphs[0]
        dp.text = desc
        _run(dp, 14, color=PS)
    _footer(s)

    # 6 demo
    s = prs.slides.add_slide(blank)
    _bar(s, prs)
    title = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12), Inches(0.6))
    p = title.text_frame.paragraphs[0]
    p.text = "Déploiement & démo"
    _run(p, 28, True, PN, "Georgia")
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.2), Inches(12.3), Inches(3.8))
    card.fill.solid()
    card.fill.fore_color.rgb = PN
    card.line.fill.background()
    tb = s.shapes.add_textbox(Inches(0.8), Inches(1.4), Inches(11.7), Inches(3.4))
    p = tb.text_frame.paragraphs[0]
    p.text = (
        "terraform apply\n"
        "docker compose up -d\n"
        "python -m orchestration.ingest_telecom\n"
        "cd dbt && dbt run && dbt test\n"
        "streamlit run dashboard/app.py"
    )
    _run(p, 16, color=PL, font="Consolas")
    sec = s.shapes.add_textbox(Inches(0.6), Inches(5.3), Inches(12), Inches(1.2))
    p = sec.text_frame.paragraphs[0]
    p.text = "Sécurité : .env + clés SA gitignorés · Runbook Ubuntu PDF · CI GitHub Actions"
    _run(p, 15, color=PS)
    _footer(s)

    # 7 close
    s = prs.slides.add_slide(blank)
    _bg(s, prs)
    t = s.shapes.add_textbox(Inches(0.8), Inches(2.3), Inches(11.5), Inches(1))
    p = t.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.text = "Merci — Questions ?"
    _run(p, 40, True, PWh, "Georgia")
    st = s.shapes.add_textbox(Inches(0.8), Inches(3.6), Inches(11.5), Inches(1.5))
    p = st.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.text = "Télécom Afrique · Groupe TELECOM\nISAMBO · LUKALI · MAWEJA · UPC 2026"
    _run(p, 16, color=PL)

    path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(path))
    print(f"PPTX: {path}")


def build_pdf(path: Path) -> None:
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("CoverH", fontName="Helvetica-Bold", fontSize=26, leading=32,
                              textColor=WHITE, alignment=TA_CENTER, spaceAfter=10))
    styles.add(ParagraphStyle("CoverS", fontName="Helvetica", fontSize=11, leading=15,
                              textColor=TEAL_L, alignment=TA_CENTER, spaceAfter=5))
    styles.add(ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=14, leading=18,
                              textColor=NAVY, spaceBefore=12, spaceAfter=6))
    styles.add(ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=11, leading=14,
                              textColor=TEAL, spaceBefore=8, spaceAfter=4))
    styles.add(ParagraphStyle("Body", fontName="Helvetica", fontSize=9.5, leading=13,
                              textColor=SLATE, alignment=TA_JUSTIFY, spaceAfter=5))
    styles.add(ParagraphStyle("BodyL", fontName="Helvetica", fontSize=9, leading=12,
                              textColor=SLATE, alignment=TA_LEFT, spaceAfter=3))
    styles.add(ParagraphStyle("Th", fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=WHITE))
    styles.add(ParagraphStyle("Td", fontName="Helvetica", fontSize=8, leading=10, textColor=SLATE))
    styles.add(ParagraphStyle("Cap", fontName="Helvetica-Oblique", fontSize=7.5, textColor=SLATE,
                              alignment=TA_CENTER, spaceBefore=2, spaceAfter=8))

    def cover(c, doc):
        c.saveState()
        c.setFillColor(NAVY)
        c.rect(0, 0, A4[0], A4[1], fill=1, stroke=0)
        c.setFillColor(TEAL)
        c.rect(0, 0, A4[0], 42 * mm, fill=1, stroke=0)
        c.setFillColor(WARM)
        c.rect(0, 42 * mm, A4[0], 2.5 * mm, fill=1, stroke=0)
        c.restoreState()

    def later(c, doc):
        c.saveState()
        c.setFillColor(TEAL)
        c.rect(0, A4[1] - 7 * mm, A4[0], 7 * mm, fill=1, stroke=0)
        c.setFillColor(NAVY)
        c.rect(0, 0, A4[0], 11 * mm, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("Helvetica", 8)
        c.drawString(14 * mm, 4 * mm, "Télécom Afrique — Rapport Capstone UPC 2026")
        c.drawRightString(A4[0] - 14 * mm, 4 * mm, f"Page {doc.page}")
        c.restoreState()

    def tbl(rows, widths):
        data = [[Paragraph(c, styles["Th"] if i == 0 else styles["Td"]) for c in row]
                for i, row in enumerate(rows)]
        t = Table(data, colWidths=widths)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LIGHT, TEAL_L]),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.Color(0.7, 0.8, 0.8)),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        return t

    story = []
    story.append(Spacer(1, 55 * mm))
    story.append(Paragraph("TÉLÉCOM AFRIQUE", styles["CoverH"]))
    story.append(Paragraph("Rapport technique — Capstone Big Data & Data Engineering", styles["CoverS"]))
    story.append(Paragraph(
        "Plateforme Modern Data Stack · Domaine groupe TÉLÉCOM<br/>Pénétration mobile, Internet & marché — focus RDC",
        styles["CoverS"],
    ))
    story.append(Spacer(1, 12 * mm))
    story.append(Paragraph(
        "ISAMBO Elika Louis (SI023922) · LUKALI Bukasa Daniel (SI013522)<br/>MAWEJA Navita Jelly (SI004022)",
        styles["CoverS"],
    ))
    story.append(Paragraph("UPC FASI Master Big Data Analytics 2026 · Prof. Mukenze N.J.", styles["CoverS"]))
    story.append(Spacer(1, 18 * mm))
    story.append(Paragraph(
        "Dataset : World Bank ICT (+ KPIs marché) — hors NYC Taxi<br/>"
        "Stack : Terraform · Docker/Kestra · GCS · BigQuery · dbt · Streamlit",
        styles["CoverS"],
    ))
    story.append(PageBreak())

    story.append(Paragraph("1. Vision et problématique", styles["H1"]))
    story.append(Paragraph(
        "Ce capstone industrialise les indicateurs télécom africains pour offrir aux décideurs en RDC "
        "une plateforme cloud reproductible : Data Lake Parquet, Warehouse BigQuery optimisé, "
        "modélisation dbt en étoile et dashboard décisionnel.",
        styles["Body"],
    ))
    story.append(Paragraph(
        "<b>Question.</b> Comment transformer les flux ICT ouverts en KPIs actionnables "
        "(mobile, Internet, ARPU) avec benchmarking des pays pairs ?",
        styles["Body"],
    ))

    story.append(Paragraph("2. Groupe & dataset", styles["H1"]))
    story.append(tbl(
        [
            ["Matricule", "Nom", "Postnom", "Prénom"],
            ["SI023922", "ISAMBO", "ELIKA", "LOUIS"],
            ["SI013522", "LUKALI", "BUKASA", "DANIEL"],
            ["SI004022", "MAWEJA", "NAVITA", "JELLY"],
        ],
        [3.5 * cm, 4 * cm, 4 * cm, 5 * cm],
    ))
    story.append(Paragraph("Tableau — composition du groupe TÉLÉCOM", styles["Cap"]))
    story.append(Paragraph(
        "Dataset : indicateurs Banque mondiale IT.CEL.SETS.P2, IT.NET.USER.ZS, IT.NET.BBND.P2 "
        "(enrichis mensuellement) + KPIs marché. Dimension temporelle <i>report_date</i>, "
        "catégories pays/région, focus Afrique et flag RDC (COD). "
        "<b>Le dataset NYC TLC Taxi est exclu.</b>",
        styles["Body"],
    ))

    story.append(Paragraph("3. Architecture", styles["H1"]))
    story.append(tbl(
        [
            ["#", "Couche", "Techno", "Rôle"],
            ["1", "IaC", "Terraform + Docker", "GCS + BQ + Kestra"],
            ["2", "Ingestion", "Python + Kestra", "DAG idempotent"],
            ["3", "Lake", "GCS Parquet", "Bronze telecom/"],
            ["4", "DWH", "BigQuery", "Partition + cluster"],
            ["5", "dbt", "Star Schema", "stg / dim / fact"],
            ["6", "BI", "Streamlit", "≥ 2 visualisations"],
        ],
        [1.2 * cm, 3 * cm, 5 * cm, 7.3 * cm],
    ))

    story.append(Paragraph("4. Optimisation & dbt", styles["H1"]))
    story.append(Paragraph(
        "Table raw et <i>fact_telecom_monthly</i> : partitionnement sur <b>report_date</b>, "
        "clustering sur <b>region</b> et <b>iso_code</b> — aligné sur les filtres dashboard. "
        "Modèles : stg_telecom_indicators, dim_country, dim_date, fact_telecom_monthly, "
        "mart_telecom_kpis. Tests unique / not_null / relationships + assert_rdc_present.",
        styles["Body"],
    ))

    story.append(Paragraph("5. Dashboard & insights", styles["H1"]))
    story.append(Paragraph(
        "Streamlit expose une courbe temporelle (mobile / 100 hab.), des barres catégorielles "
        "(Internet %, ARPU/broadband), filtres région/pays/période, et la liste des membres du groupe. "
        "Insight clé : écart mobile−Internet = opportunité offres data en RDC.",
        styles["Body"],
    ))

    story.append(Paragraph("6. Barème", styles["H1"]))
    story.append(tbl(
        [
            ["Critère", "Pts", "Couverture"],
            ["Problématique & dataset", "2", "Télécom / Afrique / World Bank"],
            ["Cloud & IaC", "3", "Terraform GCS + BigQuery"],
            ["Ingestion & orchestration", "4", "Python + Kestra"],
            ["DWH & optimisation", "3", "Partition ET clustering"],
            ["dbt & qualité", "3", "Star schema + tests"],
            ["Dashboard BI", "2", "Streamlit ≥ 2 viz"],
            ["Reproductibilité", "3", "README + runbook + CI"],
            ["Bonus", "+2", "Makefile + GitHub Actions"],
        ],
        [5 * cm, 1.5 * cm, 10 * cm],
    ))

    story.append(Paragraph("7. Démarrage", styles["H1"]))
    story.append(Paragraph(
        "1. Clone + .env + gcp-sa.json · 2. terraform apply · 3. docker compose up · "
        "4. python -m orchestration.ingest_telecom · 5. dbt run/test · "
        "6. streamlit run dashboard/app.py · Voir docs/RUNBOOK-UBUNTU.pdf",
        styles["Body"],
    ))
    story.append(Spacer(1, 6 * mm))
    story.append(HRFlowable(width="100%", thickness=1.5, color=TEAL, spaceAfter=6))
    story.append(Paragraph(
        "<b>Télécom Afrique</b> — Groupe TELECOM · Capstone UPC FASI 2026",
        styles["BodyL"],
    ))

    doc = SimpleDocTemplate(
        str(path), pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
        title="Télécom Afrique — Rapport Capstone",
        author="Groupe TELECOM UPC",
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.build(story, onFirstPage=cover, onLaterPages=later)
    print(f"PDF: {path}")


if __name__ == "__main__":
    build_pptx(DOCS / "presentation-capstone.pptx")
    build_pdf(DOCS / "rapport-projet-telecom-afrique.pdf")
