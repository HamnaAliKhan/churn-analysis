"""
Builds the project report PDF: reports/Customer_Churn_Analysis_Report.pdf
Run from the project folder:   python reports/build_report.py

Layout follows the CatCare report template: gradient cover, contents with page numbers, Times body text,
"Table N:" captions above tables, "Figure N:" captions below figures, code excerpts as figures, "pg. N" markers.
All figures come from notebooks/churn_analysis.ipynb (reports/figures/) and the dashboard (reports/screenshots/).
"""
import json
import tempfile
from importlib.metadata import version
from pathlib import Path

from PIL import Image as PILImage, ImageDraw, ImageFilter
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, ListFlowable, ListItem, PageBreak,
                                PageTemplate, Paragraph, Preformatted, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "reports" / "figures"
SHOT = ROOT / "reports" / "screenshots"
NOTEBOOK = ROOT / "notebooks" / "churn_analysis.ipynb"
OUT = ROOT / "reports" / "Customer_Churn_Analysis_Report.pdf"

AUTHOR = "Hamna Ali Khan"
DATE = "December 30, 2026"
REPO = "https://github.com/HamnaAliKhan/churn-analysis"
KAGGLE = "https://www.kaggle.com/datasets/blastchar/telco-customer-churn"
LIVE_APP = "https://telco-customer-churn-analysis-dashboard.streamlit.app/"

# ----------------------------------------------------------------------------- fonts
FONTS = Path("C:/Windows/Fonts")
for name, file in [("Times", "times.ttf"), ("Times-B", "timesbd.ttf"), ("Times-I", "timesi.ttf"),
                   ("Times-BI", "timesbi.ttf"), ("Mono", "consola.ttf"), ("Mono-B", "consolab.ttf")]:
    pdfmetrics.registerFont(TTFont(name, FONTS / file))
pdfmetrics.registerFontFamily("Times", normal="Times", bold="Times-B", italic="Times-I", boldItalic="Times-BI")
pdfmetrics.registerFontFamily("Mono", normal="Mono", bold="Mono-B", italic="Mono", boldItalic="Mono-B")

INK = colors.HexColor("#111111")
GRID = colors.HexColor("#c9c9c9")
HEAD = colors.HexColor("#e7e7e7")
ZEBRA = colors.HexColor("#f6f6f6")
LINK = "#1155cc"
CODE_RED = "#a31515"
TEAL_DARK = colors.HexColor("#0f5a61")
TEAL = colors.HexColor("#4fb8c3")
TEAL_BG = colors.HexColor("#eefafb")

PAGE_W, PAGE_H = A4
MARGIN_X = 2.55 * cm
W = PAGE_W - 2 * MARGIN_X

S = {
    "body": ParagraphStyle("body", fontName="Times", fontSize=11.5, leading=16, alignment=TA_JUSTIFY,
                           textColor=INK, spaceAfter=7),
    "h1": ParagraphStyle("h1", fontName="Times-B", fontSize=16, leading=20, spaceBefore=12, spaceAfter=8,
                         keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="Times-B", fontSize=13, leading=17, spaceBefore=9, spaceAfter=5,
                         keepWithNext=1),
    "h3": ParagraphStyle("h3", fontName="Times-B", fontSize=12, leading=16, spaceBefore=6, spaceAfter=4,
                         keepWithNext=1),
    "tcap": ParagraphStyle("tcap", fontName="Times-I", fontSize=11.5, leading=15, spaceBefore=4, spaceAfter=3,
                           keepWithNext=1),
    "fcap": ParagraphStyle("fcap", fontName="Times-I", fontSize=11.5, leading=15, alignment=TA_CENTER,
                           spaceBefore=3, spaceAfter=10),
    "cell": ParagraphStyle("cell", fontName="Times", fontSize=11, leading=13.5),
    "cellb": ParagraphStyle("cellb", fontName="Times-B", fontSize=11, leading=13.5),
    "toc_title": ParagraphStyle("toc_title", fontName="Times-B", fontSize=15, leading=20, spaceAfter=10),
    "ref": ParagraphStyle("ref", fontName="Times", fontSize=11.5, leading=15, leftIndent=18, firstLineIndent=-18,
                          spaceAfter=3),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=7.8, leading=9.8, textColor=colors.HexColor("#1f1f1f")),
    "codehead": ParagraphStyle("codehead", fontName="Mono", fontSize=7.8, leading=10,
                               textColor=colors.HexColor("#555555")),
}

story = []
counters = {"table": 0, "figure": 0}


def P(text, style="body"):
    story.append(Paragraph(text, S[style]))


def H1(text):
    story.append(Paragraph(text, S["h1"]))


def H2(text):
    story.append(Paragraph(text, S["h2"]))


def H3(text):
    story.append(Paragraph(text, S["h3"]))


def link(url, text=None):
    return f'<a href="{url}" color="{LINK}"><u>{text or url}</u></a>'


def code(text):
    return f'<font color="{CODE_RED}">{text}</font>'


def bullets(items):
    story.append(ListFlowable([ListItem(Paragraph(t, S["body"]), leftIndent=26) for t in items],
                              bulletType="bullet", start="•", leftIndent=26, bulletFontName="Times",
                              bulletFontSize=11, bulletOffsetY=-1))


def numbered(items):
    story.append(ListFlowable([ListItem(Paragraph(t, S["body"]), leftIndent=26) for t in items],
                              bulletType="1", bulletFormat="%s.", leftIndent=26, bulletFontName="Times",
                              bulletFontSize=11.5))


def table(caption, rows, widths, align_center_cols=()):
    counters["table"] += 1
    cap = Paragraph(f"<b>Table {counters['table']}:</b> {caption}", S["tcap"])
    data = [[Paragraph(str(c), S["cellb"] if r == 0 else S["cell"]) for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=[w * W for w in widths], repeatRows=1)
    style = [("GRID", (0, 0), (-1, -1), 0.6, GRID), ("BACKGROUND", (0, 0), (-1, 0), HEAD),
             ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
             ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
             ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    for r in range(2, len(rows), 2):
        style.append(("BACKGROUND", (0, r), (-1, r), ZEBRA))
    t.setStyle(TableStyle(style))
    story.append(cap)
    story.append(t)
    story.append(Spacer(1, 10))


def figure(path, caption, width=1.0, max_height=None):
    counters["figure"] += 1
    img = Image(str(path))
    ratio = img.imageHeight / img.imageWidth
    w = W * width
    h = w * ratio
    if max_height and h > max_height:
        h = max_height
        w = h / ratio
    img.drawWidth, img.drawHeight = w, h
    story.append(KeepTogether([Spacer(1, 4), img,
                               Paragraph(f"<b>Figure {counters['figure']}:</b> {caption}", S["fcap"])]))


def code_figure(filename, source, caption):
    """A code excerpt styled like an editor tab, with a figure caption."""
    counters["figure"] += 1
    lines = source.rstrip().splitlines()
    numbered_src = "\n".join(f"{i:>3}  {ln}" for i, ln in enumerate(lines, 1))
    head = Paragraph(f"<b>{filename}</b>", S["codehead"])
    longest = max(pdfmetrics.stringWidth(ln, "Mono", 7.8) for ln in numbered_src.splitlines())
    fs = min(7.8, 7.8 * (W - 16) / longest)
    body = Preformatted(numbered_src, ParagraphStyle("codefit", parent=S["code"], fontSize=fs, leading=fs * 1.27))
    t = Table([[head], [body]], colWidths=[W])
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.6, GRID), ("LINEBELOW", (0, 0), (-1, 0), 0.6, GRID),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f3f3f3")),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#fdfdfd")),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    story.append(KeepTogether([Spacer(1, 4), t,
                               Paragraph(f"<b>Figure {counters['figure']}:</b> {caption}", S["fcap"])]))


def nb_cell(contains):
    """Return the source of the notebook code cell containing `contains` (so excerpts match the real code)."""
    nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    for c in nb["cells"]:
        src = "".join(c["source"])
        if c["cell_type"] == "code" and contains in src:
            return src
    raise ValueError(f"notebook cell not found: {contains!r}")


def architecture_diagram():
    """Pipeline from raw data to outputs, drawn with vector shapes."""
    counters["figure"] += 1
    d = Drawing(W, 215)
    d.add(Rect(0, 0, W, 215, fillColor=colors.HexColor("#f7fcfc"), strokeColor=colors.HexColor("#d9eef0"),
               rx=6, ry=6))

    def box(x, y, w, h, title, lines, dark=False, fill=None, stroke=None):
        d.add(Rect(x, y, w, h, rx=5, ry=5, fillColor=TEAL_DARK if dark else (fill or colors.white),
                   strokeColor=stroke or (TEAL_DARK if dark else TEAL), strokeWidth=1))
        tc = colors.white if dark else colors.HexColor("#1b3d40")
        cy = y + h - 15
        d.add(String(x + w / 2, cy, title, fontName="Times-B", fontSize=9.5, fillColor=tc, textAnchor="middle"))
        for i, ln in enumerate(lines):
            d.add(String(x + w / 2, cy - 12 - i * 10, ln, fontName="Times", fontSize=8, fillColor=tc,
                         textAnchor="middle"))

    def arrow(x1, y1, x2, y2):
        d.add(Line(x1, y1, x2, y2, strokeColor=colors.HexColor("#3c4f52"), strokeWidth=0.9))
        import math
        a = math.atan2(y2 - y1, x2 - x1)
        p = [x2, y2, x2 - 6 * math.cos(a - 0.4), y2 - 6 * math.sin(a - 0.4),
             x2 - 6 * math.cos(a + 0.4), y2 - 6 * math.sin(a + 0.4)]
        d.add(Polygon(p, fillColor=colors.HexColor("#3c4f52"), strokeColor=None))

    bw = 88
    box(8, 85, bw, 50, "Raw data", ["Kaggle CSV", "7,043 rows × 21 cols"])
    box(118, 85, bw, 50, "Cleaning", ["pandas, NumPy", "+ 6 new features"])
    box(232, 150, 100, 50, "EDA & charts", ["Matplotlib, Seaborn,", "Plotly (18 charts)"], dark=True)
    box(232, 85, 100, 50, "Statistics", ["SciPy: chi-square,", "t-test, CIs"], dark=True)
    box(232, 20, 100, 50, "Predictive model", ["scikit-learn: logistic", "regression vs tree"], dark=True)
    box(W - 100, 20, 92, 180, "Outputs", ["", "Findings and", "recommendations", "", "Streamlit", "dashboard", "",
                                          "At-risk customer", "list (CSV)", "", "PDF report"],
        fill=colors.HexColor("#fff9ec"), stroke=colors.HexColor("#e2b24a"))
    arrow(96, 110, 118, 110)
    arrow(206, 115, 232, 172)
    arrow(206, 110, 232, 110)
    arrow(206, 105, 232, 48)
    for y in (175, 110, 45):
        arrow(332, y, W - 100, y)
    d.add(String(150, 70, "telco_churn_clean.csv", fontName="Times-I", fontSize=7.5,
                 fillColor=colors.HexColor("#5b6b6d"), textAnchor="middle"))
    story.append(KeepTogether([Spacer(1, 4), d, Paragraph(
        f"<b>Figure {counters['figure']}:</b> Project architecture, from the raw data to the outputs", S["fcap"])]))


# ============================================================================= CONTENT
story.append(Spacer(1, 1))
story.append(PageBreak())   # page 1 is the cover, drawn directly on the canvas

toc = TableOfContents(dotsMinLevel=0)
toc.levelStyles = [
    ParagraphStyle("toc0", fontName="Times", fontSize=11.5, leading=16, leftIndent=0, firstLineIndent=0),
    ParagraphStyle("toc1", fontName="Times", fontSize=11.5, leading=16, leftIndent=14, firstLineIndent=0),
]
story.append(Paragraph("Table of Contents", S["toc_title"]))
story.append(toc)
story.append(PageBreak())

# ----------------------------------------------------------------------------- 1. INTRODUCTION
H1("1. Introduction")
P("This project analyses <b>customer churn</b> at a telecom company: customers who cancel their subscription and "
  "leave. Using Python, it measures how many customers leave, finds what separates them from customers who stay, "
  "tests the main differences statistically, and builds a model that ranks current customers by their risk of "
  "leaving. The results are presented in an interactive <b>Streamlit dashboard</b> and turned into practical "
  "retention recommendations.")
P("The analysis uses the <b>IBM Telco Customer Churn</b> dataset (7,043 customers, 21 columns) from Kaggle. All "
  "work is in one executable Jupyter notebook: data cleaning with <b>pandas</b> and <b>NumPy</b>, 18 charts in "
  "<b>Matplotlib</b>, <b>Seaborn</b> and <b>Plotly</b> (4 of them interactive), hypothesis tests with "
  "<b>SciPy</b>, and a <b>logistic regression</b> model with <b>scikit-learn</b> that finds <b>77.5%</b> of the "
  "customers who leave in unseen test data. The full project is on GitHub at " + link(REPO) + ".")

H2("1.1 Problem Statement:")
P("Telecom companies earn most of their revenue from monthly subscriptions. When a customer leaves, that monthly "
  "payment stops, and winning a replacement customer costs money in marketing and discounts. In this dataset, "
  "<b>1,869 of 7,043 customers (26.5%)</b> left in the period covered, about one in four. Together they were "
  "paying about <b>$139,000 a month</b>, which is <b>30.5%</b> of all monthly revenue.")
P("The company does not know <b>which</b> customers are most likely to leave, or <b>what separates them</b> from "
  "those who stay. Without that knowledge, it cannot aim its retention offers at the right people, and it spends "
  "money on customers who would have stayed anyway.")

H2("1.2 Objectives:")
numbered([
    "Measure the churn rate overall and by contract, tenure, internet service and payment method.",
    "Test whether contract type and monthly charges are related to churn, at the 5% significance level.",
    "Build a model that finds at least 70% of the customers who leave (recall), measured on unseen test data.",
    "Give at least 3 retention recommendations, each backed by a figure from the analysis.",
    "Present the results in an interactive dashboard that a non-technical stakeholder can use.",
])

H2("1.3 Analytical Questions:")
numbered([
    "How does churn differ between month-to-month, one-year and two-year contracts?",
    "At what point in their tenure are customers most likely to leave?",
    "Do customers who leave pay higher monthly charges than those who stay?",
    "Which services and payment methods are linked to higher churn?",
    "Which current customers are most at risk and should be contacted first?",
])

H2("1.4 Why This Approach Was Chosen:")
P("The questions need three kinds of evidence. <b>Descriptive analysis and charts</b> show where churn is "
  "concentrated. <b>Hypothesis tests</b> show whether a difference is real or could be chance, which matters "
  "before a company spends money acting on it. A <b>classification model</b> is needed for the last question, "
  "because ranking thousands of individual customers by risk cannot be done by hand. Logistic regression was "
  "chosen as the main model because it is <b>interpretable</b>: each factor gets a coefficient that shows how it "
  "raises or lowers the odds of churn, so every prediction can be explained to a manager. A decision tree was "
  "built alongside it for comparison, because its if-then rules are easy for non-technical staff to follow.")

H2("1.5 Scope:")
P("The project covers the full analytics workflow on one dataset: acquisition, cleaning, exploratory analysis, "
  "visualisation, statistical testing, predictive modelling, a dashboard, and recommendations. It looks at the "
  "factors recorded in the data: contract, tenure, services, payment method, charges and basic customer profile.")
P("It does not cover data the dataset lacks, such as complaints, network quality, support calls or competitor "
  "prices. Because the data is a single snapshot, the analysis shows what is <b>linked</b> to churn, not what "
  "<b>causes</b> it. The company in the dataset is fictional (IBM sample data), so the method transfers to real "
  "data but the exact numbers do not.")

# ----------------------------------------------------------------------------- 2. EXPLANATION
H1("2. Explanation")
H2("2.1 What the Project Does:")
P("The project takes a raw customer file and turns it into answers a retention team can act on: how big the "
  "churn problem is, which customers leave, whether the differences are real, which current customers to call "
  "first, and what offers are most likely to keep them.")

H3("2.1.1 The Dataset:")
table("<i>Overview of the dataset</i>", [
    ["Item", "Detail"],
    ["Name", "Telco Customer Churn (IBM sample data)"],
    ["Source", "Kaggle: " + link(KAGGLE) + "<br/>Also published by IBM on GitHub [2]"],
    ["How obtained", "Downloaded as a CSV file and stored unchanged in data/raw/. All changes are made in code."],
    ["Size", "7,043 rows (one per customer) × 21 columns"],
    ["Column groups", "Customer (ID, gender, senior citizen, partner, dependents); Services (phone, internet, "
                      "security, backup, device protection, tech support, streaming); Account (tenure, contract, "
                      "paperless billing, payment method, monthly and total charges); Outcome (Churn: Yes/No)"],
    ["Why it suits the problem", "It records whether each customer left, together with exactly the factors the "
                                 "analytical questions ask about, and is large enough for reliable tests and a "
                                 "train/test split."],
], [0.24, 0.76])
P("Every column and its data type is listed in Appendix A.")

H3("2.1.2 How the Analysis Works:")
numbered([
    "<b>Acquire.</b> Download the dataset and keep the original file unchanged.",
    "<b>Clean.</b> Fix data types, hidden missing values and inconsistent labels; check duplicates and outliers; "
    "add useful columns; save an analysis-ready file.",
    "<b>Explore.</b> Calculate churn rates for every group, organised by the five analytical questions, with a "
    "chart and a written interpretation for each finding.",
    "<b>Test.</b> Use a chi-square test and a t-test to check whether the main differences are statistically "
    "significant, and report effect sizes and confidence intervals.",
    "<b>Predict.</b> Train a logistic regression and a decision tree, evaluate them on unseen data, and score every "
    "current customer.",
    "<b>Present.</b> Build the dashboard, write the findings and recommendations, and produce this report.",
])

H3("2.1.3 Project Outputs:")
table("<i>What the project delivers</i>", [
    ["Output", "Content", "File"],
    ["Cleaned dataset", "7,043 rows × 27 columns, no missing values", "data/processed/telco_churn_clean.csv"],
    ["Notebook", "Cleaning, EDA, 18 charts, statistics, model, all with written interpretation",
     "notebooks/churn_analysis.ipynb"],
    ["Model", "Logistic regression pipeline (77.5% recall on test data)", "models/churn_model.joblib"],
    ["At-risk list", "Current customers ranked by churn probability", "data/processed/at_risk_customers.csv"],
    ["Dashboard", "KPIs, filters, charts, at-risk list, churn-risk calculator", "dashboard/app.py"],
    ["Report", "This document", "reports/Customer_Churn_Analysis_Report.pdf"],
], [0.18, 0.45, 0.37])

H2("2.2 Project Architecture:")
P("The project is a pipeline. The raw file is cleaned once, and every later step reads the same cleaned file, so "
  "the EDA, the statistics and the model always work from identical data. The model's scores are saved to a file "
  "that the dashboard reads, so the dashboard shows exactly what the notebook produced.")
table("<i>Components of the project</i>", [
    ["Component", "File(s)", "Role"],
    ["Raw data", "data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv", "Original Kaggle file, never edited"],
    ["Analysis notebook", "notebooks/churn_analysis.ipynb", "Cleaning, EDA, statistics and modelling"],
    ["Cleaned data and scores", "data/processed/*.csv", "Analysis-ready data, risk scores, at-risk list"],
    ["Saved model", "models/churn_model.joblib", "Used by the dashboard's churn-risk calculator"],
    ["Dashboard", "dashboard/app.py, .streamlit/config.toml", "Interactive web app and its theme"],
    ["Figures", "reports/figures/", "All 18 charts (PNG, and HTML for the interactive ones)"],
    ["Report builder", "reports/build_report.py", "Generates this PDF from the saved figures"],
], [0.22, 0.42, 0.36])
architecture_diagram()

H3("2.2.1 Development Approach:")
P("The project was built in six steps, each checked before moving on: (1) defining the business problem, "
  "objectives and analytical questions in the proposal; (2) downloading the dataset and documenting its source; "
  "(3) cleaning the data, with every decision explained in the notebook; (4) exploring and visualising the data "
  "question by question, then testing the main findings statistically; (5) building, comparing and interpreting "
  "the models; and (6) building and testing the dashboard, then writing this report. The notebook is re-run from "
  "top to bottom after every change, so all its outputs always match the code.")

H3("2.2.2 Technology Stack:")


def v(pkg):
    try:
        return version(pkg)
    except Exception:
        return "installed"


table("<i>Technologies used to build the project</i>", [
    ["Layer", "Technology"],
    ["Programming language", "Python 3.14"],
    ["Development environment", "Jupyter Notebook, Visual Studio Code (VS Code)"],
    ["Data manipulation", f"pandas {v('pandas')}, NumPy {v('numpy')}"],
    ["Visualisation", f"Matplotlib {v('matplotlib')}, Seaborn {v('seaborn')}, Plotly {v('plotly')}"],
    ["Statistical analysis", f"SciPy {v('scipy')}"],
    ["Machine learning", f"scikit-learn {v('scikit-learn')}, joblib (saving the model)"],
    ["Dashboard", f"Streamlit {v('streamlit')}, with Plotly charts; hosted on Streamlit Community Cloud"],
    ["Report", f"ReportLab {v('reportlab')} (this PDF, generated by reports/build_report.py)"],
    ["Version control", "Git and GitHub (" + link(REPO) + ")"],
    ["AI assistant", "Claude by Anthropic (coding assistance and report formatting)"],
], [0.32, 0.68])

H3("2.2.3 Project Structure:")
P("Data, analysis, the dashboard and the report are kept in separate folders. The figure below shows the "
  "project as it is organised in the repository, with a note on what each part does.")
code_figure("Project folder (churn-analysis)", """\
churn-analysis/
├── .streamlit/config.toml          # dashboard theme: colours and fonts
├── dashboard/app.py                # the Streamlit dashboard
├── data/
│   ├── raw/                        # original Kaggle CSV, never edited
│   └── processed/                  # cleaned data, risk scores, at-risk list
├── models/churn_model.joblib       # saved logistic regression pipeline
├── notebooks/churn_analysis.ipynb  # cleaning, EDA, statistics, model
├── reports/
│   ├── figures/                    # 18 charts (PNG + interactive HTML)
│   ├── screenshots/                # dashboard screenshots
│   ├── build_report.py             # builds this PDF
│   └── Customer_Churn_Analysis_Report.pdf
├── README.md                       # overview, results, how to run
└── requirements.txt                # Python libraries needed""",
            "Project structure, with what each folder and file does")

# ----------------------------------------------------------------------------- 2.3 CLEANING
H2("2.3 Data Cleaning and Preprocessing:")
P("The data was loaded with pandas and inspected with " + code("info()") + ", " + code("describe()") +
  " and the unique values of every column. Each problem found, and how it was handled:")
table("<i>Cleaning checks, findings and actions</i>", [
    ["Check", "Finding", "Action and reason"],
    ["Duplicates", "0 duplicate rows; all 7,043 customer IDs unique", "None needed"],
    ["Data types", "TotalCharges stored as text", "Converted to numbers with pd.to_numeric"],
    ["Missing values", "11 TotalCharges were blank spaces, hidden from isna(). All 11 customers have tenure 0",
     "Filled with 0: they joined but have not been billed yet, so 0 is the true value. The mean would invent "
     "money; dropping them would lose real customers."],
    ["Inconsistent labels", "'No internet service' / 'No phone service' in 7 columns; SeniorCitizen stored as 0/1",
     "Merged into 'No' (internet status is already in InternetService); SeniorCitizen converted to Yes/No"],
    ["Consistency", "TotalCharges vs tenure × MonthlyCharges", "Correlation 0.9996: the charges agree"],
    ["Outliers", "1.5 × IQR rule on tenure, monthly and total charges: 0 outliers",
     "All values kept. TotalCharges is right-skewed because many customers are new, which is real behaviour"],
], [0.17, 0.37, 0.46])
code_figure("churn_analysis.ipynb · Section 3.3: missing values",
            nb_cell('df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")'),
            "Finding the hidden blanks in TotalCharges: they all belong to customers with 0 months of tenure")

H3("2.3.1 Feature Engineering:")
table("<i>New columns added to the dataset</i>", [
    ["New column", "Meaning", "Used for"],
    ["ChurnFlag", "1 = churned, 0 = stayed", "Churn rate (its mean) and the model target"],
    ["TenureGroup", "0–12, 13–24, … 61–72 months", "Q2: when customers leave"],
    ["NumServices", "Number of services held (0–8)", "Service-depth analysis"],
    ["HasInternet", "Yes / No", "Separating internet customers"],
    ["AutoPayment", "Yes if bank transfer or credit card (automatic)", "Q4: payment behaviour"],
    ["AvgMonthlySpend", "TotalCharges ÷ tenure", "Average actually paid per month"],
], [0.22, 0.42, 0.36])
P("<b>Output:</b> data/processed/telco_churn_clean.csv: 7,043 rows, 27 columns, no missing values. Checks in "
  "the code confirm that no rows were lost and that no missing values remain.")

# ----------------------------------------------------------------------------- 2.4 EDA
H2("2.4 Exploratory Data Analysis and Visualisation:")
P("The analysis is organised by the five analytical questions. The notebook contains <b>18 charts</b> made with "
  "Matplotlib, Seaborn and Plotly, <b>4 of them interactive</b> (all listed in Appendix B). The key charts are shown "
  "here. Colour is used the same way throughout: <b>blue</b> = stayed, <b>orange</b> = churned or churn rate, and "
  "the dashed grey line is the overall churn rate of 26.5%.")

H3("2.4.1 Descriptive Statistics:")
table("<i>Key measures for customers who stayed and who churned</i>", [
    ["Measure", "Stayed (n = 5,174)", "Churned (n = 1,869)"],
    ["Tenure, median (months)", "38", "10"],
    ["Monthly charge, mean / median", "$61.27 / $64.43", "$74.44 / $79.65"],
    ["Monthly charge, mode", "$20.05", "$74.40"],
    ["Monthly charge, standard deviation", "$31.09", "$24.67"],
    ["Total charges, median", "$1,679.52", "$703.55"],
], [0.44, 0.28, 0.28])
P("Churned customers are newer and pay more per month. Their total charges are lower only because they left "
  "early. The stayers' mode of $20.05 is the cheapest phone-only plan, which many loyal customers are on.")

H3("2.4.2 Q1: Churn by Contract Type:")
figure(FIG / "03_churn_by_contract.png", "Churn rate by contract type, with customer counts (Seaborn)", 0.85)
P("42.7% of month-to-month customers churned, against 11.3% on one-year and 2.8% on two-year contracts. "
  "Month-to-month is also the largest group (55% of customers) and makes up 88.6% of all churners. "
  "<b>Business meaning:</b> moving customers onto longer contracts is the most promising lever.")

H3("2.4.3 Q2: When in Their Tenure Do Customers Leave?")
figure(FIG / "04_churn_by_tenure_month.png",
       "Churn rate for each month of tenure, with a 6-month rolling average (Matplotlib)", 0.98)
P("62% of customers with one month of tenure have churned, and the rate stays around 47–52% through months 2–5. "
  "Across the first year it is 47.4%, falling steadily to 6.6% for customers with 61–72 months. <b>Business "
  "meaning:</b> the first three months are where retention effort pays off most.")

H3("2.4.4 Q3: Do Churners Pay More?")
figure(FIG / "06_monthly_charges.png",
       "Monthly charges by churn status (left) and churn rate by price band (right) (Seaborn and Matplotlib)", 1.0)
P("Churners' median bill is $80, against $64 for stayers. Churn rises from 10.9% for plans up to $35 to 37.8% at "
  "$70–90, then dips to 32.8% above $90. <b>Business meaning:</b> the customers who leave are among the most "
  "valuable. Price and fibre service overlap, which the model in Section 2.6 separates.")

H3("2.4.5 Q4: Which Services and Payment Methods Are Linked to Churn?")
table("<i>Churn rate by service and payment method</i>", [
    ["Group", "Churn rate", "Group", "Churn rate"],
    ["Fibre optic", "41.9%", "Electronic check", "45.3%"],
    ["DSL", "19.0%", "Mailed check", "19.1%"],
    ["No internet", "7.4%", "Bank transfer (automatic)", "16.7%"],
    ["Online security: with / without*", "14.6% / 41.8%", "Credit card (automatic)", "15.2%"],
    ["Tech support: with / without*", "15.2% / 41.6%", "Paperless billing: yes / no", "33.6% / 16.3%"],
    ["Streaming TV: with / without*", "30.1% / 33.5%", "Senior citizen: yes / no", "41.7% / 23.6%"],
], [0.31, 0.17, 0.33, 0.19])
P("* Among internet customers only, because the add-ons require internet.")
figure(FIG / "09_contract_internet_heatmap.png",
       "Churn rate by contract and internet service combined (Seaborn)", 0.72)
P("Fibre-optic and electronic-check customers churn at more than 40%. Online security and tech support are "
  "linked to about a third of the churn rate, while streaming add-ons make little difference. Combining the "
  "factors, <b>month-to-month fibre customers churn at 54.6%</b>, while within fibre a two-year contract brings "
  "churn down to 7.2%. <b>Business meaning:</b> fibre's high churn, even though it is the premium service, suggests "
  "a value-for-money or service-quality problem worth investigating.")
figure(FIG / "10_customer_profile.png", "Churn rate by customer profile (Matplotlib)", 1.0)
P("Seniors and customers without a partner or dependents churn more. <b>Gender makes no difference</b> (26.9% vs "
  "26.2%), so it should not be used for targeting.")

H3("2.4.6 Relationships Between Variables:")
figure(FIG / "11_correlation_heatmap.png", "Correlation between the numeric features (Seaborn)", 0.62)
P("Tenure has the strongest link with churn (r = −0.35); monthly charges have a weaker positive one (r = 0.19). "
  "Tenure and total charges are strongly correlated (0.83) because total ≈ tenure × monthly charge, so only one "
  "of them was used in the model. The interactive scatter of tenure against monthly charge (notebook and "
  "dashboard) shows churners clustering among <b>new, high-paying customers</b>: customers with 12 months or less "
  "and $70+ a month are only 12.5% of the base, but 68.1% of them churned and they make up 32% of all churners.")

# ----------------------------------------------------------------------------- 2.5 STATISTICS
H2("2.5 Statistical Analysis:")
P("The EDA showed large differences between groups. Hypothesis tests check whether those differences are real or "
  "could be due to chance, at the 5% significance level (α = 0.05) set in objective 2.")
table("<i>Hypothesis tests and results</i>", [
    ["Test", "Hypotheses", "Result", "Conclusion"],
    ["Chi-square test of independence: contract vs churn",
     "H0: contract and churn are independent<br/>H1: they are related",
     "χ² = 1184.6, df = 2, p &lt; 0.001<br/>Cramér's V = 0.41",
     "Reject H0. Strong relationship (smallest expected count 391, so the assumption is met)"],
    ["Welch's t-test: monthly charges, churned vs stayed",
     "H0: equal mean charges<br/>H1: the means differ",
     "t = 18.4, p &lt; 0.001<br/>Difference $13.18<br/>95% CI $11.77–$14.58<br/>Cohen's d = 0.45",
     "Reject H0. Churners pay more; small-to-medium effect. Mann-Whitney U agrees (p &lt; 0.001)"],
    ["95% confidence interval for the churn rate", "–",
     "Overall 25.5%–27.6%<br/>Month-to-month 41.2%–44.3%<br/>Two-year 2.0%–3.6%",
     "The contract intervals do not overlap"],
], [0.22, 0.24, 0.27, 0.27])

H3("2.5.1 Worked Example: The Chi-Square Test:")
P("The chi-square test compares the counts we observe with the counts we would expect if contract type had no "
  "link to churn. The table shows the size of the gap:")
table("<i>Observed churners vs the number expected if contract and churn were unrelated</i>", [
    ["Contract", "Customers", "Churned (observed)", "Churned (expected)", "Difference"],
    ["Month-to-month", "3,875", "1,655", "1,028.3", "+626.7 more than expected"],
    ["One year", "1,473", "166", "390.9", "−224.9 fewer"],
    ["Two year", "1,695", "48", "449.8", "−401.8 fewer"],
], [0.2, 0.15, 0.2, 0.2, 0.25])
P("Gaps this large give χ² = 1184.6, and the chance of seeing them if contract and churn were unrelated is "
  "practically zero (p ≈ 6 × 10<super>−258</super>). Cramér's V of 0.41 shows that the relationship is strong, "
  "not just detectable.")
code_figure("churn_analysis.ipynb · Section 5.3: chi-square test",
            nb_cell('observed = pd.crosstab(df["Contract"], df["Churn"])'),
            "The chi-square test of contract type against churn, with Cramér's V as the effect size")

H3("2.5.2 Why These Methods:")
bullets([
    "<b>Chi-square</b>, because contract and churn are both categorical. <b>Cramér's V</b> is reported because with "
    "7,043 customers even tiny differences can be 'significant'; the effect size shows whether a difference matters.",
    "<b>Welch's t-test</b>, because Levene's test showed the two groups have unequal variances (p &lt; 0.001). "
    "Charges are not normally distributed, but with samples of 1,869 and 5,174 the Central Limit Theorem makes the "
    "t-test valid, and the non-parametric Mann-Whitney U test gives the same answer.",
    "<b>Probability:</b> P(churn) = 26.5%, but P(churn | month-to-month) = 42.7% and P(churn | two-year) = 2.8%: "
    "a relative risk of about 15×.",
    "<b>Screening all 17 factors</b> with chi-square tests and a Bonferroni correction (because many tests raise "
    "the chance of a false positive) found 15 significant. The strongest are contract (V = 0.41), tenure group "
    "(0.35), internet service (0.32) and payment method (0.30). <b>Gender (p = 0.49) and phone service "
    "(p = 0.34) are not significant.</b>",
])
figure(FIG / "13_churn_confidence_intervals.png",
       "Churn rate by contract type with 95% confidence intervals (Matplotlib)", 0.9)

# ----------------------------------------------------------------------------- 2.6 MODEL
H2("2.6 Predictive Model:")
H3("2.6.1 Approach:")
P("Churn is a yes/no outcome, so this is a <b>binary classification</b> problem. <b>Recall</b> was chosen as the "
  "main metric: missing a customer who is about to leave costs a whole customer's revenue, while contacting one "
  "who would have stayed only costs a call or a small discount.")
bullets([
    "<b>Features:</b> 18 (tenure, monthly charges and 16 categorical columns). TotalCharges and the engineered "
    "summary columns were left out to avoid duplicated information.",
    "<b>Split:</b> stratified 80/20 (5,634 training and 1,409 test customers), both with 26.5% churn.",
    "<b>Preprocessing</b> (one-hot encoding and scaling) is inside a scikit-learn Pipeline, so nothing is learned "
    "from the test data.",
    "<b>Class imbalance</b> is handled with " + code("class_weight=\"balanced\"") + ". A baseline that predicts "
    "'nobody churns' is 73.5% accurate but finds 0% of churners, which shows why accuracy alone is misleading.",
    "<b>Decision tree</b> tuned with a 5-fold cross-validated grid search (best: maximum depth 8, at least 50 "
    "customers per leaf).",
])
code_figure("churn_analysis.ipynb · Section 6.2: preprocessing",
            nb_cell("X_train, X_test, y_train, y_test = train_test_split("),
            "Stratified train/test split and the preprocessing steps inside the pipeline")

H3("2.6.2 Results on Unseen Test Data:")
table("<i>Model performance on the 1,409 test customers (CV = 5-fold cross-validation on training data)</i>", [
    ["Model", "Recall", "Precision", "F1", "ROC-AUC", "Accuracy", "CV ROC-AUC"],
    ["Logistic regression (chosen)", "77.5%", "50.8%", "0.614", "0.839", "74.1%", "0.845"],
    ["Decision tree", "79.7%", "52.0%", "0.629", "0.836", "75.1%", "0.833"],
    ["Baseline (always 'stay')", "0%", "–", "–", "0.5", "73.5%", "–"],
], [0.28, 0.1, 0.13, 0.08, 0.12, 0.13, 0.16])
figure(FIG / "14_confusion_matrices.png", "Confusion matrices on the test set (Seaborn)", 0.95)
P("<b>Both models beat the 70% recall target.</b> Logistic regression was chosen: its recall is almost the same, "
  "but it has a higher cross-validated ROC-AUC (0.845 vs 0.833) and F1, and its coefficients explain each "
  "prediction. About half of the flagged customers are false alarms; since a retention call costs far less than a "
  "lost customer, this trade-off is acceptable.")
figure(FIG / "15_roc_curves.png", "ROC curves: both models rank customers far better than chance (Matplotlib)",
       0.55)

H3("2.6.3 What Drives the Prediction:")
figure(FIG / "16_odds_ratios.png",
       "Logistic regression odds ratios: above 1× raises the odds of churn, below 1× lowers them (Matplotlib)", 0.95)
P("Holding the other factors equal, a month-to-month customer has about <b>4× the churn odds</b> of a two-year "
  "customer (1.72 ÷ 0.41). Fibre optic raises the odds 2.38×, even after accounting for its higher price. Each "
  "extra ~25 months of tenure roughly halves them (0.47×). Online security (0.70×) and tech support (0.75×) lower "
  "them. These match the EDA and the statistical tests, which shows the model is learning real patterns.")
figure(FIG / "17_decision_tree.png", "The decision tree's first three levels of rules (scikit-learn)", 1.0)
P("The tree agrees. Its first question is whether the customer is on a month-to-month contract (57% of the tree's "
  "importance), followed by tenure (14%) and fibre optic (10%). Its highest-risk rule is <b>month-to-month + "
  "fibre optic + 13 months or less</b>.")

H3("2.6.4 Choosing the Decision Threshold:")
table("<i>Effect of the probability threshold on the test set (logistic regression)</i>", [
    ["Threshold", "Customers flagged", "Share flagged", "Recall", "Precision"],
    ["0.3", "805", "57.1%", "93.0%", "43.2%"],
    ["0.4", "687", "48.8%", "85.8%", "46.7%"],
    ["0.5 (used)", "571", "40.5%", "77.5%", "50.8%"],
    ["0.6", "478", "33.9%", "69.5%", "54.4%"],
    ["0.7", "363", "25.8%", "59.6%", "61.4%"],
], [0.2, 0.22, 0.2, 0.19, 0.19])
P("The default threshold of 0.5 meets the 70% target with a margin while keeping the contact list manageable. A "
  "company with a small budget could use 0.7 and contact only the customers the model is most sure about.")

H3("2.6.5 Q5: Which Current Customers to Contact First:")
P("Every customer was scored by a model that had not seen them in training (5-fold cross-validated predictions), "
  "and the 5,174 current customers were placed in three risk tiers:")
table("<i>Risk tiers of current customers</i>", [
    ["Risk tier", "Probability", "Current customers", "Monthly revenue", "Actual churn in tier*"],
    ["High", "≥ 70%", "650", "$52,632", "62.8%"],
    ["Medium", "50–70%", "728", "$50,586", "34.6%"],
    ["Low", "&lt; 50%", "3,796", "$213,768", "9.2%"],
], [0.15, 0.15, 0.22, 0.2, 0.28])
P("* Across all customers, which shows that the tiers separate risk well. The top-ranked current customers share "
  "one profile: month-to-month, fibre optic, electronic check, no online security or tech support, and under 20 "
  "months of tenure. The ranked list is saved as data/processed/at_risk_customers.csv and shown in the dashboard.")

# ----------------------------------------------------------------------------- 2.7 TESTING
H2("2.7 Testing and Evaluation:")
P("The notebook runs from top to bottom with no errors or warnings, and every number in this report comes from "
  "its outputs. The model was chosen with cross-validation on the training data only, and checked once on the "
  "held-out test set. The dashboard was tested with Streamlit's automated testing tool (AppTest):")
table("<i>Dashboard test scenarios and results</i>", [
    ["Scenario", "Expected", "Result"],
    ["Default view", "All customers", "7,043 customers, 26.5% churn, $139,131 lost per month, 650 high-risk"],
    ["Filter: month-to-month + fibre optic", "Matches the notebook", "2,128 customers, 54.6% churn (+28.1 points)"],
    ["Filter: no internet", "Add-on chart replaced", "Message explains that add-ons need internet"],
    ["All contract options switched off", "No crash", "Warning: no customers match these filters"],
    ["Reset all filters", "Back to defaults", "7,043 customers, 26.5% churn"],
    ["Predict: new month-to-month fibre customer, electronic check", "High risk", "83.7%, with 5 suggested actions"],
    ["Predict: 5-year two-year DSL customer, credit card", "Low risk", "5.7%"],
], [0.38, 0.2, 0.42])
table("<i>Objectives and whether they were met</i>", [
    ["#", "Objective", "Result", "Met?"],
    ["1", "Measure churn overall and by contract, tenure, internet service and payment method",
     "Overall 26.5%; all breakdowns in Section 2.4", "Yes"],
    ["2", "Test contract type and monthly charges against churn at the 5% level",
     "Both significant, p &lt; 0.001 (Section 2.5)", "Yes"],
    ["3", "Find at least 70% of churners on unseen test data", "Recall 77.5% (Section 2.6)", "Yes"],
    ["4", "At least 3 recommendations backed by figures", "5 recommendations (Section 3.2)", "Yes"],
    ["5", "Interactive dashboard for non-technical users", "Streamlit dashboard (Section 4)", "Yes"],
], [0.05, 0.47, 0.37, 0.11])

# ----------------------------------------------------------------------------- 3. INSIGHTS
H1("3. Business Insights and Recommendations")
H2("3.1 Key Findings:")
table("<i>Key findings, evidence and business implications</i>", [
    ["#", "Finding", "Evidence", "Business implication"],
    ["1", "Contract type is the strongest churn factor",
     "42.7% month-to-month vs 2.8% two-year; V = 0.41; 4× odds in the model",
     "Contract length is the main lever; month-to-month customers need the most attention"],
    ["2", "Churn is concentrated in the first year", "47.4% at 0–12 months vs 6.6% at 61–72; 62% at month 1",
     "Early experience decides loyalty; customers who pass year one tend to stay for years"],
    ["3", "Churners are higher-paying customers", "+$13/month on average (p &lt; 0.001); 37.8% churn at $70–90",
     "Churn removes the most valuable revenue: $139k a month, 30.5% of the total"],
    ["4", "Fibre customers churn most despite paying most", "41.9% churn; 2.38× odds even after price",
     "A possible service-quality or value problem with fibre"],
    ["5", "Security and tech support are linked to staying", "≈15% churn with vs ≈42% without",
     "Support-type add-ons may make customers 'stickier'"],
    ["6", "Manual payment is linked to churn", "Electronic check 45.3% vs automatic methods ≈16%",
     "Payment friction or low commitment; an easy target"],
    ["7", "A high-risk group can be identified in advance", "650 high-risk current customers; 62.8% tier churn",
     "Retention budget can be focused instead of spread across everyone"],
], [0.05, 0.27, 0.33, 0.35])

H2("3.2 Recommendations:")
P("Each recommendation is tied to a figure from the analysis. The impact figures are <b>illustrative</b>: they "
  "assume a share of churners could be kept, which would need to be tested.")
table("<i>Retention recommendations</i>", [
    ["#", "Recommendation", "Backed by", "How it helps"],
    ["1", "<b>Contract upgrade offer:</b> a discount or perk for moving from month-to-month to a 1- or 2-year "
          "contract, starting with fibre customers",
     "42.7% vs 11.3% / 2.8% churn; month-to-month fibre 54.6%",
     "Month-to-month churners paid $120,847 a month; keeping 10% of them would protect about $12,000 a month"],
    ["2", "<b>First-90-days onboarding:</b> welcome call, first-bill walk-through and a check-in at month 2–3",
     "62% churn at month 1; 47.4% in the first year",
     "First-year churners paid $68,954 a month; early contact catches problems before customers decide to leave"],
    ["3", "<b>Bundle online security and tech support into fibre plans</b>, or offer them free for 3 months",
     "≈15% vs ≈42% churn; 971 churners were fibre customers with neither",
     "Raises engagement on the highest-churn service and opens a conversation about service quality"],
    ["4", "<b>Automatic payment incentive:</b> a small monthly discount for switching from electronic check",
     "45.3% vs ≈16% churn; 1,294 current customers still pay by e-check", "Low-cost, easy to run, removes friction"],
    ["5", "<b>Monthly at-risk outreach</b> using the model's ranked list, starting with the high tier",
     "650 high-risk customers worth $52,632 a month; 62.8% tier churn",
     "Focuses a limited retention budget where it matters most"],
], [0.05, 0.35, 0.28, 0.32])
P("<b>Measuring success:</b> each offer should first go to a random half of the targeted customers (an A/B test), "
  "comparing churn after 3–6 months. This also tests whether the links found here are causal.")

H2("3.3 Users of the Analysis:")
table("<i>Who uses the results, and how</i>", [
    ["User", "Need", "What the project offers"],
    ["Retention team", "Who should we call this month?", "The ranked at-risk list, with each customer's profile"],
    ["Marketing", "Which offers are worth funding?", "Recommendations backed by churn rates and revenue at risk"],
    ["Management", "How big is the problem, and where?", "Dashboard KPIs and filters for any customer group"],
    ["Customer service", "Is this caller likely to leave?", "The dashboard's churn-risk calculator, with suggested "
                                                             "actions"],
], [0.2, 0.33, 0.47])

# ----------------------------------------------------------------------------- 4. SCREENSHOTS
H1("4. Screenshots")
P("The dashboard is built with Streamlit (dashboard/app.py) and is deployed on Streamlit Community Cloud at " +
  link(LIVE_APP) + ". It can also be run locally with " + code("streamlit run dashboard/app.py") +
  ". It has a dark sidebar with filters and a light main area with five KPIs and five tabs. Every number and chart updates when a filter changes. The screenshots below are from the "
  "running dashboard.")
figure(SHOT / "01_overview.png",
       "Overview tab: five KPIs and churn rate by contract, tenure, internet service and payment method", 1.0)
figure(SHOT / "06_filtered.png",
       "The same tab filtered to month-to-month fibre customers: churn rises to 54.6% (+28.1 points)", 1.0)
figure(SHOT / "02_drivers.png",
       "Churn drivers tab: monthly charges, add-on services, contract × internet heatmap and tenure vs charges",
       1.0, max_height=640)
figure(SHOT / "03_at_risk.png",
       "At-risk customers tab: risk tiers with revenue, probability distribution and the ranked contact list", 1.0)
figure(SHOT / "04_predict.png",
       "Predict a customer tab: a new month-to-month fibre customer scores 83.7% (high risk), with suggested "
       "actions", 1.0)
figure(SHOT / "05_findings.png",
       "Key findings tab: findings, recommendations and limitations in plain language", 1.0)

# ----------------------------------------------------------------------------- 5. LIMITATIONS & CONCLUSION
H1("5. Limitations and Conclusion")
H2("5.1 Limitations and Future Work:")
bullets([
    "<b>Fictional data.</b> The dataset is IBM sample data for a made-up company. The method transfers to real "
    "data; the exact numbers do not.",
    "<b>Single snapshot.</b> The data shows what is <i>linked</i> to churn, not what <i>causes</i> it. For example, "
    "customers who already plan to stay may choose two-year contracts.",
    "<b>Missing variables.</b> There is no data on complaints, support calls, network outages, competitor prices "
    "or satisfaction, which are likely churn drivers.",
    "<b>Cleaning assumptions.</b> The 11 blank total charges were treated as 0 (all had tenure 0), and 'No "
    "internet service' was treated as 'No' for add-ons.",
    "<b>Model.</b> Precision is about 0.5, so the model suits low-cost actions rather than expensive offers to "
    "everyone flagged. It must be retrained as prices and behaviour change.",
    "<b>Illustrative impact.</b> The revenue figures in the recommendations are estimates based on an assumption, "
    "and should be confirmed with controlled tests.",
])
P("<b>Future work:</b> add complaint and network-quality data; test the recommendations with A/B experiments; try "
  "other models such as random forests or gradient boosting; estimate customer lifetime value so offers can be "
  "matched to each customer's worth; and deploy the dashboard online.")

H2("5.2 Conclusion:")
P("This project carried out a complete analytics workflow on customer churn: defining the problem, cleaning the "
  "data, exploring it through 18 visualisations, testing the main relationships statistically, building and "
  "evaluating a predictive model, and presenting the results in an interactive dashboard. The answer to the "
  "business problem is clear: <b>churn is concentrated among new, month-to-month, fibre-optic customers who pay "
  "by electronic check and do not use support add-ons.</b> The company can identify these customers in advance "
  "(77.5% recall) and act on five specific, evidence-based recommendations. All five objectives were met.")

H2("5.3 Innovations and Challenges:")
P("<b>Innovations:</b> every chart and number is generated by code from the raw file, so the whole analysis can "
  "be re-run and checked; every important chart carries a written interpretation of what it shows, the pattern "
  "and its business meaning; effect sizes are reported alongside p-values so that 'significant' does not get "
  "confused with 'important'; each customer is scored by a model that never saw them in training; and the "
  "dashboard adds a live churn-risk calculator that suggests actions from the findings.")
P("<b>Challenges:</b> finding missing values that pandas could not see (blank spaces in TotalCharges); handling "
  "class imbalance, where a useless model looks 73.5% accurate; avoiding duplicated information between tenure, "
  "monthly and total charges; choosing recall over accuracy and explaining the trade-off with precision; and "
  "making the dashboard filters easy to use (the first version's dropdowns showed 'No results' when every option "
  "was selected, so they were replaced with toggle buttons).")

# ----------------------------------------------------------------------------- REFERENCES
H1("References")
refs = [
    "IBM. <i>Telco Customer Churn</i> [dataset]. Kaggle. " + link(KAGGLE),
    "IBM. telco-customer-churn-on-icp4d [GitHub repository]. "
    + link("https://github.com/IBM/telco-customer-churn-on-icp4d"),
    "Saylani IT Academy. <i>Data Analytics with Python: Final Capstone Project, Student Task Sheet and Assessment "
    "Brief</i>.",
    "McKinney, W. pandas documentation. " + link("https://pandas.pydata.org/docs/"),
    "Harris, C. R. et al. (2020). Array programming with NumPy. <i>Nature</i>, 585, 357–362. "
    + link("https://numpy.org/doc/"),
    "Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. <i>Computing in Science &amp; Engineering</i>, "
    "9(3), 90–95. " + link("https://matplotlib.org"),
    "Waskom, M. (2021). seaborn: statistical data visualization. <i>Journal of Open Source Software</i>, 6(60), "
    "3021. " + link("https://seaborn.pydata.org"),
    "Plotly Technologies Inc. Plotly Python graphing library. " + link("https://plotly.com/python/"),
    "Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. "
    "<i>Nature Methods</i>, 17, 261–272. " + link("https://docs.scipy.org"),
    "Pedregosa, F. et al. (2011). Scikit-learn: Machine learning in Python. <i>Journal of Machine Learning "
    "Research</i>, 12, 2825–2830. " + link("https://scikit-learn.org"),
    "Streamlit documentation. Streamlit Inc. " + link("https://docs.streamlit.io"),
    "Anthropic. (2026). <i>Claude (Opus 5.5)</i> [Large language model]. " + link("https://www.anthropic.com/claude"),
    "Customer churn analysis source code, GitHub repository. " + link(REPO),
    "Customer Churn Dashboard (live app), Streamlit Community Cloud. " + link(LIVE_APP),
]
for i, r in enumerate(refs, 1):
    P(f"<b>[{i}]</b> {r}", "ref")

# ----------------------------------------------------------------------------- APPENDICES
story.append(PageBreak())
H1("Appendix A: Dataset Variables")
P("All 21 original columns, with their data type as loaded. The 6 engineered columns are listed in Table 8.")
table("<i>Columns of the raw dataset (data/raw/)</i>", [
    ["#", "Column", "Type (as loaded)", "Description"],
    ["1", "customerID", "text", "Unique customer identifier"],
    ["2", "gender", "text", "Female / Male"],
    ["3", "SeniorCitizen", "integer (0/1)", "Whether the customer is 65 or older"],
    ["4", "Partner", "text", "Yes / No"],
    ["5", "Dependents", "text", "Yes / No"],
    ["6", "tenure", "integer", "Months with the company (0–72)"],
    ["7", "PhoneService", "text", "Yes / No"],
    ["8", "MultipleLines", "text", "Yes / No / No phone service"],
    ["9", "InternetService", "text", "DSL / Fiber optic / No"],
    ["10", "OnlineSecurity", "text", "Yes / No / No internet service"],
    ["11", "OnlineBackup", "text", "Yes / No / No internet service"],
    ["12", "DeviceProtection", "text", "Yes / No / No internet service"],
    ["13", "TechSupport", "text", "Yes / No / No internet service"],
    ["14", "StreamingTV", "text", "Yes / No / No internet service"],
    ["15", "StreamingMovies", "text", "Yes / No / No internet service"],
    ["16", "Contract", "text", "Month-to-month / One year / Two year"],
    ["17", "PaperlessBilling", "text", "Yes / No"],
    ["18", "PaymentMethod", "text", "Electronic check / Mailed check / Bank transfer (automatic) / "
                                    "Credit card (automatic)"],
    ["19", "MonthlyCharges", "decimal", "Current monthly bill in USD ($18.25–$118.75)"],
    ["20", "TotalCharges", "text (should be decimal)", "Total billed to date in USD"],
    ["21", "Churn", "text", "Yes = left, No = stayed (the target)"],
], [0.06, 0.24, 0.22, 0.48])

H1("Appendix B: All 18 Charts")
table("<i>Every chart in the notebook (saved in reports/figures/)</i>", [
    ["#", "Chart", "Type", "Library", "Interactive"],
    ["1", "Outliers in tenure and charges", "Box plot", "Matplotlib", "No"],
    ["2", "Stayed vs churned customers", "Bar", "Matplotlib", "No"],
    ["3", "Churn rate by contract", "Bar", "Seaborn", "No"],
    ["4", "Churn rate by month of tenure", "Line", "Matplotlib", "No"],
    ["5", "Tenure distribution, stacked by churn", "Histogram", "Seaborn", "No"],
    ["6", "Monthly charges and churn by price band", "Box + bar", "Seaborn, Matplotlib", "No"],
    ["7", "Churn by internet service and payment method", "Bar", "Plotly", "Yes"],
    ["8", "Churn with and without each add-on", "Dot plot", "Plotly", "Yes"],
    ["9", "Contract × internet service", "Heatmap", "Seaborn", "No"],
    ["10", "Customer profile (senior, partner, dependents, gender)", "Small multiples", "Matplotlib", "No"],
    ["11", "Correlation of numeric features", "Heatmap", "Seaborn", "No"],
    ["12", "Tenure vs monthly charge", "Scatter", "Plotly", "Yes"],
    ["13", "Churn rate with 95% confidence intervals", "Interval plot", "Matplotlib", "No"],
    ["14", "Confusion matrices", "Heatmap", "Seaborn", "No"],
    ["15", "ROC curves", "Line", "Matplotlib", "No"],
    ["16", "Logistic regression odds ratios", "Bar (log scale)", "Matplotlib", "No"],
    ["17", "Decision tree rules", "Tree diagram", "scikit-learn", "No"],
    ["18", "Churn probability of current customers", "Histogram", "Plotly", "Yes"],
], [0.06, 0.42, 0.17, 0.2, 0.15])

H1("Appendix C: Running the Project")
P("Source code: " + link(REPO) + ". Live dashboard: " + link(LIVE_APP) + ". To run it locally from the project folder:")
code_figure("Terminal", """\
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
jupyter notebook notebooks/churn_analysis.ipynb   # the analysis (Run All)
streamlit run dashboard/app.py                    # the dashboard
python reports/build_report.py                    # rebuild this report""",
            "Commands to set up and run the project")


# ============================================================================= PAGE ART & BUILD
ART = Path(tempfile.mkdtemp())


def make_art():
    # cover background: soft cyan/mint blobs on white, like the template
    w, h = 1240, 1754
    img = PILImage.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(img)
    d.ellipse((820, -260, 1480, 380), fill=(120, 226, 236))
    d.ellipse((980, 160, 1420, 600), fill=(170, 240, 230))
    d.ellipse((-260, 1380, 380, 1980), fill=(120, 220, 236))
    d.ellipse((-120, 1560, 520, 2040), fill=(165, 236, 238))
    img = img.filter(ImageFilter.GaussianBlur(110))
    img.save(ART / "cover.png")
    # page-number glow
    # colour is solid cyan everywhere; only the alpha is blurred, so the edge fades without a dark fringe
    alpha = PILImage.new("L", (240, 240), 0)
    ImageDraw.Draw(alpha).ellipse((60, 60, 180, 180), fill=255)
    alpha = alpha.filter(ImageFilter.GaussianBlur(22))
    g = PILImage.new("RGBA", (240, 240), (40, 225, 235, 255))
    g.putalpha(alpha)
    g.save(ART / "glow.png")


def small_caps(c, x, y, text, size, font="Times"):
    """Draw text in small capitals: capital letters full size, the rest as smaller capitals."""
    for word_i, word in enumerate(text.split(" ")):
        if word_i:
            x += pdfmetrics.stringWidth(" ", font, size) * 0.9
        for ch in word:
            if ch.isupper() or not ch.isalpha():
                fs = size
            else:
                fs = size * 0.78
            c.setFont(font, fs)
            c.drawString(x, y, ch.upper())
            x += pdfmetrics.stringWidth(ch.upper(), font, fs)


def draw_cover(c, doc):
    c.saveState()
    c.drawImage(str(ART / "cover.png"), 0, 0, PAGE_W, PAGE_H)
    x = 72
    # logo (same image as the dashboard favicon) above the title, with rounded corners
    logo, size = ROOT / "dashboard" / "assets" / "favicon.png", 54
    c.saveState()
    path = c.beginPath()
    path.roundRect(x, 598, size, size, 9)
    c.clipPath(path, stroke=0, fill=0)
    c.drawImage(str(logo), x, 598, size, size)
    c.restoreState()
    c.setFillColor(INK)
    c.setFont("Times-B", 19)
    c.drawString(x, 696, "Saylani IT Academy")
    c.setFont("Times", 12)
    c.drawString(x, 679, "Data Analytics with Python")
    small_caps(c, x, 540, "Customer Churn", 50)
    small_caps(c, x, 494, "Telecom Retention Analysis", 30)
    c.setFont("Times", 12.5)
    c.drawString(x, 462, "Data Analytics with Python: Final Capstone Project")
    c.drawString(x, 446, "Customer Churn Analysis: Project Report")
    c.setFont("Times-B", 17)
    c.drawString(x, 232, "Submitted by:")
    c.drawString(x, 212, AUTHOR)
    lines = [
        ("Project Type: ", "Exploratory, Statistical and Predictive Analysis with an Interactive Dashboard"),
        ("Institution: ", "Saylani IT Academy"),
        ("Dataset: ", "IBM Telco Customer Churn (Kaggle), 7,043 customers"),
        ("GitHub Repo: ", REPO),
        ("Live App: ", LIVE_APP),
        ("Date: ", DATE),
    ]
    yy = 190
    for label, val in lines:
        c.setFont("Times-B", 10.5)
        c.drawString(x, yy, label)
        lw = pdfmetrics.stringWidth(label, "Times-B", 10.5)
        c.setFont("Times", 10.5)
        if val.startswith("http"):
            c.setFillColor(colors.HexColor(LINK))
            c.drawString(x + lw, yy, val)
            tw = pdfmetrics.stringWidth(val, "Times", 10.5)
            c.setStrokeColor(colors.HexColor(LINK))
            c.setLineWidth(0.5)
            c.line(x + lw, yy - 1.5, x + lw + tw, yy - 1.5)
            c.linkURL(val, (x + lw, yy - 3, x + lw + tw, yy + 10), relative=0)
            c.setFillColor(INK)
        else:
            c.drawString(x + lw, yy, val)
        yy -= 13.5
    c.restoreState()


def draw_page(c, doc):
    c.saveState()
    gx, gy = PAGE_W - MARGIN_X - 22, 24
    c.drawImage(str(ART / "glow.png"), gx - 30, gy - 30, 60, 60, mask="auto")
    c.setFont("Times", 10)
    c.setFillColor(INK)
    c.drawCentredString(gx, gy - 3, f"pg. {doc.page - 1}")
    c.restoreState()


class ReportDoc(BaseDocTemplate):
    def __init__(self, filename, **kw):
        super().__init__(filename, **kw)
        frame = Frame(MARGIN_X, 2.3 * cm, W, PAGE_H - 2.3 * cm - 2.2 * cm, id="body",
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate(id="page", frames=[frame], onPage=self._decorate)])

    def _decorate(self, c, doc):
        if doc.page == 1:
            draw_cover(c, doc)
        else:
            draw_page(c, doc)

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name in ("h1", "h2"):
            level = 0 if flowable.style.name == "h1" else 1
            text = flowable.getPlainText()
            key = f"h{self.seq.nextf('heading')}"
            self.canv.bookmarkPage(key)
            self.notify("TOCEntry", (level, text, self.page - 1, key))


make_art()
doc = ReportDoc(str(OUT), pagesize=A4, title="Customer Churn Analysis: Project Report", author=AUTHOR,
                subject="Data Analytics with Python: Final Capstone Project")
doc.multiBuild(story)
print("Saved", OUT)
