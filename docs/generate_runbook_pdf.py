"""Génère docs/RUNBOOK-UBUNTU.pdf — runbook opérationnel designé."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    Flowable,
    HRFlowable,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "RUNBOOK-UBUNTU.pdf"

NAVY = colors.Color(0.06, 0.18, 0.28)
TEAL = colors.Color(0.07, 0.45, 0.48)
TEAL_DARK = colors.Color(0.05, 0.35, 0.38)
TEAL_LIGHT = colors.Color(0.88, 0.95, 0.95)
SLATE = colors.Color(0.25, 0.30, 0.35)
WARM = colors.Color(0.93, 0.55, 0.18)
WHITE = colors.white
LIGHT = colors.Color(0.97, 0.98, 0.98)
CODE_BG = colors.Color(0.10, 0.16, 0.22)
CODE_FG = colors.Color(0.85, 0.93, 0.90)
OK_GREEN = colors.Color(0.15, 0.55, 0.40)


class PhaseBanner(Flowable):
    """Bandeau de phase numérotée."""

    def __init__(self, number: str, title: str, width: float):
        super().__init__()
        self.number = number
        self.title = title
        self.width = width
        self.height = 16 * mm

    def draw(self):
        self.canv.setFillColor(TEAL)
        self.canv.roundRect(0, 0, self.width, self.height, 4, fill=1, stroke=0)
        self.canv.setFillColor(WARM)
        self.canv.circle(10 * mm, self.height / 2, 5.5 * mm, fill=1, stroke=0)
        self.canv.setFillColor(NAVY)
        self.canv.setFont("Helvetica-Bold", 11)
        self.canv.drawCentredString(10 * mm, self.height / 2 - 3, self.number)
        self.canv.setFillColor(WHITE)
        self.canv.setFont("Helvetica-Bold", 12)
        self.canv.drawString(20 * mm, self.height / 2 - 3.5, self.title)


class CheckRow(Flowable):
    """Ligne checklist avec case à cocher."""

    def __init__(self, text: str, width: float):
        super().__init__()
        self.text = text
        self.width = width
        self.height = 8 * mm

    def draw(self):
        self.canv.setStrokeColor(TEAL)
        self.canv.setLineWidth(1.2)
        self.canv.rect(1 * mm, 1.5 * mm, 4 * mm, 4 * mm, fill=0, stroke=1)
        self.canv.setFillColor(SLATE)
        self.canv.setFont("Helvetica", 9)
        self.canv.drawString(8 * mm, 2.5 * mm, self.text[:110])


def styles():
    s = getSampleStyleSheet()
    s.add(ParagraphStyle(name="CoverH", fontName="Helvetica-Bold", fontSize=28, leading=34,
                         textColor=WHITE, alignment=TA_CENTER, spaceAfter=10))
    s.add(ParagraphStyle(name="CoverS", fontName="Helvetica", fontSize=11, leading=15,
                         textColor=TEAL_LIGHT, alignment=TA_CENTER, spaceAfter=5))
    s.add(ParagraphStyle(name="H1", fontName="Helvetica-Bold", fontSize=14, leading=18,
                         textColor=NAVY, spaceBefore=14, spaceAfter=6))
    s.add(ParagraphStyle(name="H2", fontName="Helvetica-Bold", fontSize=11, leading=14,
                         textColor=TEAL_DARK, spaceBefore=9, spaceAfter=4))
    s.add(ParagraphStyle(name="Body", fontName="Helvetica", fontSize=9.5, leading=13,
                         textColor=SLATE, alignment=TA_JUSTIFY, spaceAfter=5))
    s.add(ParagraphStyle(name="BodyL", fontName="Helvetica", fontSize=9.5, leading=13,
                         textColor=SLATE, alignment=TA_LEFT, spaceAfter=3))
    s.add(ParagraphStyle(name="Tip", fontName="Helvetica-Oblique", fontSize=9, leading=12,
                         textColor=TEAL_DARK, alignment=TA_LEFT, spaceBefore=3, spaceAfter=6,
                         leftIndent=4, rightIndent=4))
    s.add(ParagraphStyle(name="CodeBlock", fontName="Courier", fontSize=7.5, leading=10,
                         textColor=CODE_FG, backColor=CODE_BG))
    s.add(ParagraphStyle(name="Th", fontName="Helvetica-Bold", fontSize=8, leading=10,
                         textColor=WHITE))
    s.add(ParagraphStyle(name="Td", fontName="Helvetica", fontSize=8, leading=10,
                         textColor=SLATE))
    s.add(ParagraphStyle(name="Cap", fontName="Helvetica-Oblique", fontSize=7.5, leading=9,
                         textColor=SLATE, alignment=TA_CENTER, spaceBefore=2, spaceAfter=8))
    s.add(ParagraphStyle(name="Step", fontName="Helvetica-Bold", fontSize=10, leading=13,
                         textColor=WARM, spaceBefore=8, spaceAfter=3))
    return s


_STYLE_CACHE = None


def get_styles():
    global _STYLE_CACHE
    if _STYLE_CACHE is None:
        _STYLE_CACHE = styles()
    return _STYLE_CACHE


def code_block(text: str, width: float) -> Table:
    pre = Preformatted(text.strip("\n"), get_styles()["CodeBlock"])
    t = Table([[pre]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
        ("BOX", (0, 0), (-1, -1), 0, CODE_BG),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def tip_box(text: str, width: float, st) -> Table:
    p = Paragraph(f"<b>Astuce — </b>{text}", st["Tip"])
    t = Table([[p]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), TEAL_LIGHT),
        ("BOX", (0, 0), (-1, -1), 1.5, TEAL),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def nice_table(rows, col_widths, header=True):
    t = Table(rows, colWidths=col_widths, repeatRows=1 if header else 0)
    cmds = [
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.Color(0.72, 0.8, 0.8)),
    ]
    if header:
        cmds += [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LIGHT, TEAL_LIGHT]),
            ("TEXTCOLOR", (0, 1), (-1, -1), SLATE),
        ]
    else:
        cmds += [("ROWBACKGROUNDS", (0, 0), (-1, -1), [LIGHT, TEAL_LIGHT]),
                 ("TEXTCOLOR", (0, 0), (-1, -1), SLATE)]
    t.setStyle(TableStyle(cmds))
    return t


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(TEAL)
    canvas.rect(0, A4[1] - 7 * mm, A4[0], 7 * mm, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont("Helvetica", 7)
    canvas.drawString(14 * mm, A4[1] - 4.8 * mm, "RUNBOOK UBUNTU  ·  Télécom Afrique")
    canvas.drawRightString(A4[0] - 14 * mm, A4[1] - 4.8 * mm, "Capstone Big Data UPC 2026")

    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, A4[0], 11 * mm, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(14 * mm, 4 * mm, "Déploiement · Tests · Dual-boot Docker")
    canvas.drawRightString(A4[0] - 14 * mm, 4 * mm, f"Page {doc.page}")
    canvas.restoreState()


def cover_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, A4[0], A4[1], fill=1, stroke=0)
    # bande latérale
    canvas.setFillColor(TEAL)
    canvas.rect(0, 0, 12 * mm, A4[1], fill=1, stroke=0)
    canvas.setFillColor(WARM)
    canvas.rect(12 * mm, 0, 2.5 * mm, A4[1], fill=1, stroke=0)
    # bas
    canvas.setFillColor(TEAL)
    canvas.rect(0, 0, A4[0], 42 * mm, fill=1, stroke=0)
    canvas.setFillColor(WARM)
    canvas.rect(0, 42 * mm, A4[0], 2.5 * mm, fill=1, stroke=0)
    # badge
    canvas.setFillColor(TEAL_LIGHT)
    canvas.roundRect(55 * mm, A4[1] - 55 * mm, 100 * mm, 12 * mm, 3, fill=1, stroke=0)
    canvas.setFillColor(TEAL_DARK)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawCentredString(A4[0] / 2, A4[1] - 51 * mm, "DOCUMENT OPÉRATIONNEL")
    canvas.restoreState()


def build():
    st = get_styles()
    W = A4[0] - 36 * mm
    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="Runbook Ubuntu — Télécom Afrique",
        author="UPC FASI Master Big Data Analytics",
    )
    story = []

    # —— COVER ——
    story.append(Spacer(1, 58 * mm))
    story.append(Paragraph("RUNBOOK UBUNTU", st["CoverH"]))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("Télécom Afrique", st["CoverS"]))
    story.append(Paragraph(
        "Lancer · Déployer · Tester la plateforme Modern Data Stack<br/>"
        "Docker sur Ubuntu (dual-boot) · GCP · Kestra · dbt · Streamlit",
        st["CoverS"],
    ))
    story.append(Spacer(1, 18 * mm))
    story.append(Paragraph(
        "Université Protestante au Congo — FASI<br/>"
        "Master Big Data Analytics 2026 · Capstone / Examen pratique",
        st["CoverS"],
    ))
    story.append(Spacer(1, 22 * mm))
    story.append(Paragraph(
        "Repo GitHub<br/>https://github.com/JellyMnavita/big_data_sant-_afrique",
        st["CoverS"],
    ))
    story.append(PageBreak())

    # —— SOMMAIRE VISUEL ——
    story.append(Paragraph("Parcours en 5 phases", st["H1"]))
    story.append(Paragraph(
        "Ce runbook est la procédure de référence pour démarrer le projet depuis "
        "<b>Ubuntu</b> (là où Docker est installé en dual-boot), déployer le Cloud, "
        "puis valider que tout le barème d’examen est couvert.",
        st["Body"],
    ))
    hdr = [Paragraph(x, st["Th"]) for x in ["Phase", "Objectif", "Résultat attendu"]]
    body = [
        [Paragraph(a, st["Td"]), Paragraph(b, st["Td"]), Paragraph(c, st["Td"])]
        for a, b, c in [
            ["0 · Dual-boot", "Placer le code sur le disque Linux", "Clone dans ~/projets (ext4)"],
            ["1 · Prérequis", "Docker, Python, Terraform, GCP", "hello-world + clé SA OK"],
            ["2 · Config", "Fichier .env + credentials", "Variables chargées"],
            ["3 · Déploiement", "Terraform → Kestra → ingest → dbt → BI", "Pipeline end-to-end vert"],
            ["4 · Tests", "Checklist complète + clone vierge", "Prêt soutenance / soumission"],
        ]
    ]
    story.append(nice_table([hdr] + body, [3.2 * cm, 7 * cm, 6.3 * cm]))
    story.append(Paragraph("Figure — feuille de route opérationnelle", st["Cap"]))

    # —— PHASE 0 ——
    story.append(PhaseBanner("0", "Contexte dual-boot Windows ↔ Ubuntu", W))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "Docker est sur <b>Ubuntu</b>. Effectuez tout le déploiement conteneurisé "
        "(Kestra) sous Ubuntu. Les credentials GCP se créent une fois et se recopient "
        "dans <font face='Courier'>credentials/gcp-sa.json</font>.",
        st["Body"],
    ))
    hdr = [Paragraph(x, st["Th"]) for x in ["Situation", "Action recommandée"]]
    rows = [
        ["Docker uniquement sur Ubuntu", "Déployer Kestra / compose sous Ubuntu"],
        ["Projet déjà sur Windows", "Recloner sous Ubuntu (recommandé)"],
        ["Credentials GCP", "Copier gcp-sa.json dans credentials/"],
        ["Données data/processed", "Non versionnées — régénérer via ingest"],
    ]
    story.append(nice_table(
        [hdr] + [[Paragraph(a, st["Td"]), Paragraph(b, st["Td"])] for a, b in rows],
        [6.5 * cm, 10 * cm],
    ))
    story.append(Paragraph("Option A — reclone propre (recommandé)", st["H2"]))
    story.append(code_block(
        "cd ~ && mkdir -p ~/projets && cd ~/projets\n"
        "git clone https://github.com/JellyMnavita/big_data_sant-_afrique.git\n"
        "cd big_data_sant-_afrique",
        W,
    ))
    story.append(Paragraph("Option B — dossier Windows monté", st["H2"]))
    story.append(code_block(
        'cd "/mnt/c/Users/Jelly/3D Objects/programmation/Python Project/Big Data"',
        W,
    ))
    story.append(tip_box(
        "Sous NTFS (/mnt/c), les volumes Docker sont souvent lents. "
        "Préférez un clone sur le système de fichiers Linux (ext4) dans ~/projets/.",
        W, st,
    ))

    # —— PHASE 1 ——
    story.append(Spacer(1, 4 * mm))
    story.append(PhaseBanner("1", "Prérequis Ubuntu", W))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("1.1 Vérifier Docker", st["H2"]))
    story.append(code_block(
        "docker --version && docker compose version\n"
        "sudo systemctl status docker\n"
        "sudo systemctl start docker          # si inactif\n"
        "sudo usermod -aG docker $USER       # puis se reconnecter\n"
        "docker run --rm hello-world",
        W,
    ))
    story.append(Paragraph("1.2 Installer les outils", st["H2"]))
    story.append(code_block(
        "sudo apt update\n"
        "sudo apt install -y python3 python3-venv python3-pip git make curl unzip\n\n"
        "# Terraform\n"
        "curl -fsSL https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor \\\n"
        "  -o /usr/share/keyrings/hashicorp-archive-keyring.gpg\n"
        "echo \"deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] \\\n"
        "  https://apt.releases.hashicorp.com $(lsb_release -cs) main\" | \\\n"
        "  sudo tee /etc/apt/sources.list.d/hashicorp.list\n"
        "sudo apt update && sudo apt install -y terraform",
        W,
    ))
    story.append(Paragraph("1.3 Compte Google Cloud (une seule fois)", st["H2"]))
    story.append(Paragraph(
        "Créer un projet GCP avec facturation, un compte de service avec les rôles "
        "<b>storage.objectAdmin</b>, <b>bigquery.dataEditor</b>, <b>bigquery.jobUser</b>, "
        "télécharger la clé JSON puis :",
        st["Body"],
    ))
    story.append(code_block(
        "mkdir -p credentials\n"
        "cp ~/Téléchargements/votre-cle.json credentials/gcp-sa.json\n"
        "chmod 600 credentials/gcp-sa.json",
        W,
    ))

    # —— PHASE 2 ——
    story.append(Spacer(1, 4 * mm))
    story.append(PhaseBanner("2", "Configuration locale", W))
    story.append(Spacer(1, 3 * mm))
    story.append(code_block(
        "cd ~/projets/big_data_sant-_afrique\n"
        "python3 -m venv .venv && source .venv/bin/activate\n"
        "pip install -U pip && pip install -r requirements.txt\n"
        "cp .env.example .env && nano .env",
        W,
    ))
    story.append(Paragraph("Variables obligatoires dans .env", st["H2"]))
    story.append(code_block(
        "GCP_PROJECT_ID=mon-projet-gcp\n"
        "GCP_REGION=europe-west1\n"
        "GCP_LOCATION=EU\n"
        "GCS_BUCKET_NAME=upc-telecom-afrique-datalake-VOTRENOM   # unique mondial\n"
        "BQ_DATASET_RAW=telecom_afrique_raw\n"
        "BQ_DATASET_ANALYTICS=telecom_afrique_analytics\n"
        "GOOGLE_APPLICATION_CREDENTIALS=./credentials/gcp-sa.json",
        W,
    ))
    story.append(code_block(
        "set -a && source .env && set +a\n"
        'export GOOGLE_APPLICATION_CREDENTIALS="$(pwd)/credentials/gcp-sa.json"\n'
        "gcloud auth activate-service-account --key-file=\"$GOOGLE_APPLICATION_CREDENTIALS\"\n"
        'gcloud config set project "$GCP_PROJECT_ID"',
        W,
    ))

    story.append(PageBreak())

    # —— PHASE 3 ——
    story.append(PhaseBanner("3", "Déploiement — ordre strict", W))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "Ne pas inverser les étapes. Le Cloud (A) avant l’ingestion Cloud (C) ; "
        "dbt (D) après la table raw ; le dashboard (E) en dernier.",
        st["Body"],
    ))

    story.append(Paragraph("ÉTAPE A — Infrastructure Cloud (Terraform)", st["Step"]))
    story.append(code_block(
        "cd terraform\n"
        "cp terraform.tfvars.example terraform.tfvars   # éditer project_id + bucket_name\n"
        "terraform init && terraform plan && terraform apply\n"
        "cd ..\n\n"
        'gsutil ls "gs://${GCS_BUCKET_NAME}/"\n'
        'bq ls --project_id="$GCP_PROJECT_ID"',
        W,
    ))
    story.append(Paragraph(
        "<b>Attendu :</b> outputs datalake_bucket, datasets raw + analytics, "
        "table telecom_indicators_raw partitionnée (DAY) et clusterisée (region, iso_code).",
        st["Body"],
    ))

    story.append(Paragraph("ÉTAPE B — Orchestrateur Docker (Kestra)", st["Step"]))
    story.append(code_block(
        "docker compose up -d\n"
        "docker compose ps\n"
        "docker compose logs -f kestra    # Ctrl+C pour quitter\n"
        "# UI : http://localhost:8080\n"
        "# Flow : orchestration/kestra/ingest_telecom_daily.yml",
        W,
    ))

    story.append(Paragraph("ÉTAPE C — Ingestion Bronze → GCS → BigQuery", st["Step"]))
    story.append(code_block(
        "source .venv/bin/activate\n"
        "set -a && source .env && set +a\n"
        'export GOOGLE_APPLICATION_CREDENTIALS="$(pwd)/credentials/gcp-sa.json"\n'
        "python -m orchestration.ingest_telecom\n"
        "# Démo sans Cloud :\n"
        "python -m orchestration.ingest_telecom --local-only",
        W,
    ))
    story.append(Paragraph(
        "<b>Attendu :</b> ~400k+ lignes, Parquet local, upload gs://…/bronze/telecom/, "
        "load BigQuery WRITE_TRUNCATE OK.",
        st["Body"],
    ))

    story.append(Paragraph("ÉTAPE D — dbt Silver / Gold", st["Step"]))
    story.append(code_block(
        "cd dbt\n"
        "dbt deps --profiles-dir .\n"
        "dbt debug --profiles-dir .     # All checks passed!\n"
        "dbt run --profiles-dir .\n"
        "dbt test --profiles-dir .\n"
        "dbt docs generate --profiles-dir .\n"
        "cd ..",
        W,
    ))
    story.append(Paragraph(
        "<b>Attendu :</b> stg_telecom_indicators, dim_country, dim_date, fact_telecom_monthly, "
        "mart_africa_kpis + tests verts (dont présence RDC / COD).",
        st["Body"],
    ))

    story.append(Paragraph("ÉTAPE E — Dashboard Streamlit", st["Step"]))
    story.append(code_block(
        "streamlit run dashboard/app.py\n"
        "# → http://localhost:8501\n"
        "# Vérifier : courbe temporelle + barres catégorielles + filtres + RDC",
        W,
    ))

    story.append(Paragraph("Raccourcis Make", st["H2"]))
    story.append(code_block(
        "make up | make apply | make ingest | make dbt-run | make dbt-test\n"
        "make dashboard | make pipeline",
        W,
    ))

    story.append(PageBreak())

    # —— PHASE 4 TESTS ——
    story.append(PhaseBanner("4", "Plan de tests — tout bien fait ?", W))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "Cocher chaque case avant la vidéo et la soumission. "
        "Objectif : zéro case vide.",
        st["Body"],
    ))

    story.append(Paragraph("4.1 Structure & sécurité", st["H2"]))
    for t in [
        "S1  Repo clonable depuis une machine vierge",
        "S2  Aucun .env / gcp-sa.json sur GitHub",
        "S3  .env.example présent",
        "S4  Arborescence : terraform/, dbt/, orchestration/, dashboard/, docker-compose.yml",
        "S5  Dataset ≠ NYC Taxi (World Bank ICT / Télécom)",
    ]:
        story.append(CheckRow(t, W))
    story.append(code_block(
        "git ls-files | grep -E '\\.env$|gcp-sa\\.json' \\\n"
        "  && echo \"ERREUR: secret versionné\" || echo \"OK secrets\"",
        W,
    ))

    story.append(Paragraph("4.2 Infrastructure", st["H2"]))
    for t in [
        "I1  docker compose ps → kestra + postgres Up",
        "I2  Kestra UI http://localhost:8080",
        "I3  terraform apply → bucket + 2 datasets BQ",
        "I4  Table raw : partition date + cluster continent,iso_code",
    ]:
        story.append(CheckRow(t, W))
    story.append(code_block(
        'bq show --format=prettyjson "${GCP_PROJECT_ID}:${BQ_DATASET_RAW}.telecom_indicators_raw" \\\n'
        "  | grep -E 'timePartitioning|clustering|field'",
        W,
    ))

    story.append(Paragraph("4.3 Ingestion", st["H2"]))
    for t in [
        "N1  Ingest Cloud sans erreur",
        "N2  Parquet Bronze visible dans GCS",
        "N3  COUNT(*) BigQuery ≫ 1000",
        "N4  Relancer ingest → idempotent (TRUNCATE, pas de doublons)",
    ]:
        story.append(CheckRow(t, W))
    story.append(code_block(
        "bq query --use_legacy_sql=false \\\n"
        "  \"SELECT COUNT(*) n, COUNT(DISTINCT continent) c\n"
        "   FROM \\`${GCP_PROJECT_ID}.${BQ_DATASET_RAW}.telecom_indicators_raw\\`\"",
        W,
    ))

    story.append(Paragraph("4.4 dbt & qualité", st["H2"]))
    for t in [
        "D1  dbt debug → All checks passed",
        "D2  dbt run → 5 modèles OK",
        "D3  dbt test → 0 failing",
        "D4  Star Schema dims + fact présents",
        "D5  fact partitionnée + clusterisée",
    ]:
        story.append(CheckRow(t, W))
    story.append(code_block(
        "bq query --use_legacy_sql=false \\\n"
        "  \"SELECT COUNT(*) n_rdc FROM \\`${GCP_PROJECT_ID}.${BQ_DATASET_ANALYTICS}_marts.dim_country\\`\n"
        "   WHERE iso_code = 'COD'\"   # attendu : 1",
        W,
    ))

    story.append(Paragraph("4.5 Dashboard", st["H2"]))
    for t in [
        "B1  Streamlit sur :8501",
        "B2  Source BigQuery (Gold) ou Parquet local",
        "B3  Viz temporelle (nouveaux cas)",
        "B4  Viz catégorielle (vaccination / mortalité)",
        "B5  Filtres pays + période",
        "B6  RDC sélectionnable / insight affiché",
    ]:
        story.append(CheckRow(t, W))

    story.append(PageBreak())
    story.append(Paragraph("4.6 Test à blanc — clone vierge (jalon examen)", st["H2"]))
    story.append(Paragraph(
        "Sur Ubuntu, dans un dossier <b>neuf</b>. Si ce scénario passe, "
        "la reproductibilité (critère 7 / 3 pts) est acquise.",
        st["Body"],
    ))
    story.append(code_block(
        "cd /tmp && rm -rf big_data_sant-_afrique\n"
        "git clone https://github.com/JellyMnavita/big_data_sant-_afrique.git\n"
        "cd big_data_sant-_afrique\n"
        "cp /chemin/vers/.env .env\n"
        "mkdir -p credentials && cp /chemin/vers/gcp-sa.json credentials/\n"
        "python3 -m venv .venv && source .venv/bin/activate\n"
        "pip install -r requirements.txt\n"
        "set -a && source .env && set +a\n"
        'export GOOGLE_APPLICATION_CREDENTIALS="$(pwd)/credentials/gcp-sa.json"\n'
        "cd terraform && terraform init && terraform apply -auto-approve && cd ..\n"
        "docker compose up -d\n"
        "python -m orchestration.ingest_telecom\n"
        "cd dbt && dbt deps --profiles-dir . && dbt run --profiles-dir . \\\n"
        "  && dbt test --profiles-dir . && cd ..\n"
        "streamlit run dashboard/app.py",
        W,
    ))

    # —— DEMO + TROUBLE ——
    story.append(Paragraph("5. Ordre recommandé pour la vidéo (5–7 min)", st["H1"]))
    demo = [
        "1. Repo GitHub + schéma d’architecture",
        "2. terraform apply / console GCP (bucket + BigQuery)",
        "3. docker compose ps + UI Kestra",
        "4. Logs ou relance d’ingestion",
        "5. dbt test + lineage docs",
        "6. Streamlit : 2 viz + filtre RDC",
        "7. Rappeler .env.example et absence de secrets",
    ]
    for d in demo:
        story.append(Paragraph(f"• {d}", st["BodyL"]))

    story.append(Paragraph("6. Dépannage rapide", st["H1"]))
    trouble = [
        ["Problème", "Solution"],
        ["permission denied Docker", "usermod -aG docker $USER puis re-login"],
        ["Port 8080 occupé", "lsof -i :8080 ou changer le mapping compose"],
        ["Réseau / DNS World Bank", "API World Bank + fallback synthétique"],
        ["dbt debug échoue", "Chemin absolu gcp-sa.json + GCP_PROJECT_ID"],
        ["Bucket name exists", "Changer GCS_BUCKET_NAME (unique mondial)"],
        ["Streamlit sans données", "Lancer ingest (--local-only au minimum)"],
        ["Compose lent sur /mnt/c", "Recloner sur disque Linux ~/projets"],
    ]
    story.append(nice_table(
        [[Paragraph(a, st["Th"] if i == 0 else st["Td"]),
          Paragraph(b, st["Th"] if i == 0 else st["Td"])] for i, (a, b) in enumerate(trouble)],
        [5.5 * cm, 11 * cm],
    ))

    story.append(Paragraph("7. Checklist finale soumission", st["H1"]))
    for t in [
        "Repo GitHub public à jour",
        "README + runbook PDF + rapport PDF + PPTX",
        "Terraform + Docker + ingest + dbt + Streamlit validés sur Ubuntu",
        "Toutes les cases de la phase 4 cochées",
        "Capsule vidéo 5–7 min enregistrée",
        "Peer review (jour 14) planifié",
    ]:
        story.append(CheckRow(t, W))

    story.append(Spacer(1, 8 * mm))
    story.append(HRFlowable(width="100%", thickness=2, color=TEAL, spaceAfter=8))
    story.append(Paragraph(
        "<b>Télécom Afrique</b> — Runbook Ubuntu · Capstone UPC FASI 2026<br/>"
        "Terraform · Docker/Kestra · GCS · BigQuery · dbt · Streamlit",
        st["BodyL"],
    ))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.build(story, onFirstPage=cover_page, onLaterPages=header_footer)
    print(f"PDF écrit : {OUT}")


if __name__ == "__main__":
    build()
