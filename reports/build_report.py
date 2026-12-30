"""
Builds the project report PDF: reports/Customer_Churn_Analysis_Report.pdf
Run from the project folder:   python reports/build_report.py

All figures come from notebooks/churn_analysis.ipynb (charts saved in reports/figures/).
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer,
                                Table, TableStyle, ListFlowable, ListItem)

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "reports" / "figures"
OUT = ROOT / "reports" / "Customer_Churn_Analysis_Report.pdf"

AUTHOR = "Hamna Ali Khan"
DATE = "29 December 2026"

# ----------------------------------------------------------------------------- fonts & styles
FONT_DIR = Path("C:/Windows/Fonts")
pdfmetrics.registerFont(TTFont("Arial", FONT_DIR / "arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", FONT_DIR / "arialbd.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Italic", FONT_DIR / "ariali.ttf"))
pdfmetrics.registerFont(TTFont("Arial-BoldItalic", FONT_DIR / "arialbi.ttf"))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic",
                              boldItalic="Arial-BoldItalic")

INK, INK2, RULE = colors.HexColor("#1a1a19"), colors.HexColor("#52514e"), colors.HexColor("#d9d8d2")
ACCENT, ACCENT_BG, HEAD_BG = colors.HexColor("#1c5cab"), colors.HexColor("#eef4fc"), colors.HexColor("#f3f2ee")

S = {
    "title": ParagraphStyle("title", fontName="Arial-Bold", fontSize=24, leading=30, textColor=INK, spaceAfter=10),
    "subtitle": ParagraphStyle("subtitle", fontName="Arial", fontSize=13, leading=18, textColor=INK2),
    "h1": ParagraphStyle("h1", fontName="Arial-Bold", fontSize=15, leading=19, textColor=ACCENT,
                         spaceBefore=14, spaceAfter=6, keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="Arial-Bold", fontSize=11.5, leading=15, textColor=INK,
                         spaceBefore=9, spaceAfter=4, keepWithNext=1),
    "body": ParagraphStyle("body", fontName="Arial", fontSize=10, leading=14.2, textColor=INK, spaceAfter=6),
    "small": ParagraphStyle("small", fontName="Arial", fontSize=8.6, leading=11.5, textColor=INK2),
    "caption": ParagraphStyle("caption", fontName="Arial-Italic", fontSize=8.6, leading=11.5, textColor=INK2,
                              spaceBefore=3, spaceAfter=10),
    "cell": ParagraphStyle("cell", fontName="Arial", fontSize=8.8, leading=11.4, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="Arial-Bold", fontSize=8.8, leading=11.4, textColor=INK),
    "callout": ParagraphStyle("callout", fontName="Arial", fontSize=10, leading=14.2, textColor=INK),
}

story = []
P = lambda text, style="body": story.append(Paragraph(text, S[style]))
H1 = lambda text: story.append(Paragraph(text, S["h1"]))
H2 = lambda text: story.append(Paragraph(text, S["h2"]))
GAP = lambda h=6: story.append(Spacer(1, h))
W = A4[0] - 4.4 * cm   # usable text width


def bullets(items, style="body"):
    story.append(ListFlowable(
        [ListItem(Paragraph(t, S[style]), leftIndent=12, value="•") for t in items],
        bulletType="bullet", start="•", leftIndent=12, bulletFontName="Arial", bulletFontSize=9))


def numbered(items):
    story.append(ListFlowable(
        [ListItem(Paragraph(t, S["body"]), leftIndent=16) for t in items],
        bulletType="1", leftIndent=16, bulletFontName="Arial-Bold", bulletFontSize=9.5))


def table(rows, widths, header=True, bold_first_col=False):
    data = [[Paragraph(str(c), S["cellb"] if (header and r == 0) or (bold_first_col and i == 0) else S["cell"])
             for i, c in enumerate(row)] for r, row in enumerate(rows)]
    t = Table(data, colWidths=[w * W for w in widths], repeatRows=1 if header else 0)
    style = [("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("LINEBELOW", (0, 0), (-1, -1), 0.5, RULE),
             ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
             ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), HEAD_BG), ("LINEBELOW", (0, 0), (-1, 0), 0.8, INK2)]
    t.setStyle(TableStyle(style))
    story.append(t)
    GAP(8)


def figure(name, caption, width=1.0):
    path = FIG / name
    img = Image(str(path))
    ratio = img.imageHeight / img.imageWidth
    img.drawWidth = W * width
    img.drawHeight = W * width * ratio
    story.append(KeepTogether([img, Paragraph(caption, S["caption"])]))


def callout(text):
    t = Table([[Paragraph(text, S["callout"])]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), ACCENT_BG),
                           ("LINEBEFORE", (0, 0), (0, -1), 3, ACCENT),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    story.append(t)
    GAP(10)


# ============================================================================= TITLE PAGE
story.append(Spacer(1, 5 * cm))
P("Customer Churn Analysis", "title")
P("Finding which telecom customers are likely to leave, and how to keep them", "subtitle")
GAP(28)
table([
    ["Student", AUTHOR],
    ["Institute", "Saylani IT Academy"],
    ["Course", "Data Analytics with Python: Final Capstone Project"],
    ["Project domain", "Customer Churn Analysis (domain 2)"],
    ["Dataset", "IBM Telco Customer Churn (Kaggle), 7,043 customers"],
    ["Submission date", DATE],
], [0.28, 0.72], header=False, bold_first_col=True)
story.append(Spacer(1, 3 * cm))
P("<b>Project files:</b> notebooks/churn_analysis.ipynb (cleaning, EDA, statistics, model) · "
  "dashboard/app.py (Streamlit dashboard) · data/ (raw and cleaned data) · reports/figures/ (all charts).", "small")
story.append(PageBreak())

# ============================================================================= CONTENTS
H1("Contents")
table([
    ["Section", ""],
    ["Executive summary", "Key results on one page"],
    ["1. Business problem and objectives", "Task 1"],
    ["2. Data collection and description", "Task 2"],
    ["3. Data cleaning and preprocessing", "Task 3"],
    ["4. Exploratory data analysis and visualisation", "Tasks 4 and 5"],
    ["5. Statistical analysis", "Task 6"],
    ["6. Predictive analysis", "Task 7"],
    ["7. Interactive dashboard", "Task 8"],
    ["8. Insights, recommendations and limitations", "Task 9"],
    ["9. Conclusion", ""],
    ["References", ""],
], [0.65, 0.35])

# ============================================================================= EXECUTIVE SUMMARY
H1("Executive summary")
P("A telecom company lost <b>1,869 of its 7,043 customers (26.5%)</b> in the period covered by the data. "
  "Those customers were paying about <b>$139,000 a month</b> between them, which is <b>30.5%</b> of total "
  "monthly revenue. This project used Python to find which customers leave, what they have in common, and "
  "which current customers should be contacted first.")
H2("What we found")
bullets([
    "<b>Contract type is the strongest factor.</b> 42.7% of month-to-month customers churned, against 2.8% of "
    "two-year customers. A chi-square test confirms a strong relationship (p &lt; 0.001, Cramér's V = 0.41).",
    "<b>The first year is the danger window.</b> 47.4% of customers in their first 12 months churned, against "
    "6.6% after five years.",
    "<b>Customers who leave pay more:</b> about $13 more per month on average (Welch t-test, p &lt; 0.001).",
    "<b>Fibre-optic (41.9%) and electronic-check (45.3%) customers churn the most.</b> Internet customers "
    "with online security or tech support churn at about 15%, against about 42% without them.",
    "<b>Highest-risk segment:</b> month-to-month + fibre optic + electronic check, with 60.4% churn "
    "(1,307 customers).",
])
H2("What we built")
bullets([
    "A <b>logistic regression model</b> that finds <b>77.5%</b> of churners in unseen test data, beating the "
    "70% target. It flags <b>650 current customers as high risk</b> (about $52,600 of monthly revenue).",
    "An <b>interactive Streamlit dashboard</b> with filters, KPIs, an at-risk contact list and a live "
    "churn-risk calculator.",
])
H2("What we recommend")
numbered([
    "Move month-to-month customers onto 1–2 year contracts with a discount.",
    "Run a first-90-days onboarding programme for new customers.",
    "Bundle online security and tech support into fibre plans.",
    "Reward customers for switching to automatic payment.",
    "Contact the model's high-risk customers every month, starting from the top of the list.",
])
callout("<b>All four objectives in the proposal were met.</b> The results show what is <i>linked</i> to churn in "
        "one snapshot of a fictional company. They do not prove cause, so recommendations should be tested on a "
        "small group first.")

# ============================================================================= 1. BUSINESS PROBLEM
H1("1. Business problem and objectives")
H2("1.1 Context")
P("Telecom companies earn most of their revenue from monthly subscriptions. When a customer leaves "
  "(<i>churns</i>), that monthly payment stops, and winning a replacement customer costs money in marketing and "
  "discounts. Keeping existing customers is therefore a central business goal. The company in this project offers "
  "phone and internet services (DSL and fibre optic), add-ons such as online security and streaming, and three "
  "contract types: month-to-month, one-year and two-year.")
H2("1.2 Problem")
P("About one in four customers left. The company does not know <b>which</b> customers are most likely to leave or "
  "<b>what separates them</b> from those who stay, so it cannot aim retention offers at the right people.")
H2("1.3 Purpose and measurable objectives")
table([
    ["#", "Objective", "Result", "Met?"],
    ["1", "Measure the churn rate overall and by contract, tenure, internet service and payment method",
     "Overall 26.5%; all breakdowns in Section 4", "Yes"],
    ["2", "Test whether contract type and monthly charges are related to churn at the 5% level",
     "Both significant, p &lt; 0.001 (Section 5)", "Yes"],
    ["3", "Build a model that finds at least 70% of churners (recall) on unseen test data",
     "Recall 77.5% (logistic regression), 79.7% (decision tree)", "Yes"],
    ["4", "Give at least 3 retention recommendations, each backed by a figure from the analysis",
     "5 recommendations (Section 8)", "Yes"],
], [0.05, 0.47, 0.38, 0.10])
H2("1.4 Analytical questions")
numbered([
    "How does churn differ between month-to-month, one-year and two-year contracts?",
    "At what point in their tenure are customers most likely to leave?",
    "Do customers who leave pay higher monthly charges than those who stay?",
    "Which services and payment methods are linked to higher churn?",
    "Which current customers are most at risk and should be contacted first?",
])

# ============================================================================= 2. DATA
H1("2. Data collection and description")
table([
    ["Item", "Detail"],
    ["Dataset", "Telco Customer Churn, IBM sample data"],
    ["Source and URL", "Kaggle: https://www.kaggle.com/datasets/blastchar/telco-customer-churn<br/>"
                       "Also published by IBM: https://github.com/IBM/telco-customer-churn-on-icp4d"],
    ["How obtained", "Downloaded as a CSV file (WA_Fn-UseC_-Telco-Customer-Churn.csv) and stored unchanged in "
                     "data/raw/. All changes are made in code, so the original is never modified."],
    ["Size", "7,043 rows (one per customer) × 21 columns"],
    ["Time frame", "A single snapshot; churn means the customer left within the last month of the period"],
], [0.2, 0.8])
H2("2.1 Variables and data types")
table([
    ["Group", "Column", "Type (as loaded)", "Description"],
    ["ID", "customerID", "text", "Unique customer identifier"],
    ["Customer", "gender", "text", "Female / Male"],
    ["", "SeniorCitizen", "integer (0/1)", "Whether the customer is 65 or older"],
    ["", "Partner, Dependents", "text", "Yes / No"],
    ["Services", "PhoneService, MultipleLines", "text", "Phone line, and more than one line"],
    ["", "InternetService", "text", "DSL / Fiber optic / No"],
    ["", "OnlineSecurity, OnlineBackup, DeviceProtection, TechSupport, StreamingTV, StreamingMovies",
     "text", "Add-ons: Yes / No / No internet service"],
    ["Account", "tenure", "integer", "Months with the company (0–72)"],
    ["", "Contract", "text", "Month-to-month / One year / Two year"],
    ["", "PaperlessBilling", "text", "Yes / No"],
    ["", "PaymentMethod", "text", "Electronic check / Mailed check / Bank transfer (automatic) / "
                                  "Credit card (automatic)"],
    ["", "MonthlyCharges", "decimal", "Current monthly bill in USD ($18.25–$118.75)"],
    ["", "TotalCharges", "text (should be decimal)", "Total billed to date in USD"],
    ["Outcome", "Churn", "text", "Yes = left, No = stayed (the target)"],
], [0.12, 0.33, 0.18, 0.37])
H2("2.2 Why this dataset suits the problem")
P("It records whether each customer left, together with exactly the factors the analytical questions ask about: "
  "contract, tenure, services, payment method and charges. It is large enough for reliable statistics and a "
  "train/test split, and it is widely used, so the results can be checked against public work. "
  "<b>Limitation:</b> the company is fictional (IBM created the data for teaching), so the numbers describe "
  "this sample rather than a real operator.")

# ============================================================================= 3. CLEANING
H1("3. Data cleaning and preprocessing")
P("The data was loaded and inspected with Pandas (<i>info</i>, <i>describe</i>, unique values per column). "
  "Each problem found and how it was handled:")
table([
    ["Check", "Finding", "Action and reason"],
    ["Duplicates", "0 duplicate rows; all 7,043 customer IDs unique", "None needed"],
    ["Data types", "TotalCharges stored as text", "Converted to numeric with pd.to_numeric"],
    ["Missing values", "11 TotalCharges were blank spaces, hidden from isna(). All 11 customers have tenure = 0",
     "Filled with 0. These customers joined but have not been billed yet, so 0 is the true value. "
     "Filling with the mean would invent money; dropping would lose real customers."],
    ["Inconsistent labels", "'No internet service' / 'No phone service' in 7 columns; SeniorCitizen as 0/1",
     "Merged into 'No' (internet status is already in InternetService). SeniorCitizen converted to Yes/No "
     "to match the other columns."],
    ["Consistency", "TotalCharges vs tenure × MonthlyCharges", "Correlation 0.9996, so the charges agree. "
                                                              "No action."],
    ["Outliers", "1.5 × IQR rule on tenure, monthly and total charges: 0 outliers",
     "All values kept. TotalCharges is right-skewed because many customers are new, which is real behaviour "
     "and not an error."],
], [0.15, 0.37, 0.48])
H2("3.1 Feature engineering")
table([
    ["New column", "Meaning", "Used for"],
    ["ChurnFlag", "1 = churned, 0 = stayed", "Churn rates (the mean) and the model target"],
    ["TenureGroup", "0–12, 13–24, … 61–72 months", "Q2: when customers leave"],
    ["NumServices", "Number of services held (0–8)", "Service-depth analysis"],
    ["HasInternet", "Yes / No", "Separating internet customers"],
    ["AutoPayment", "Yes if bank transfer or credit card (automatic)", "Q4: payment behaviour"],
    ["AvgMonthlySpend", "TotalCharges ÷ tenure", "Average actually paid per month"],
], [0.2, 0.42, 0.38])
P("<b>Output:</b> data/processed/telco_churn_clean.csv, with 7,043 rows, 27 columns and no missing values. "
  "Checks in the code confirm that no rows were lost and no missing values remain.")

# ============================================================================= 4. EDA
H1("4. Exploratory data analysis and visualisation")
P("The analysis is organised by the five analytical questions. The notebook contains 18 charts made with "
  "Matplotlib, Seaborn and Plotly, including 4 interactive Plotly charts (internet/payment churn, add-on "
  "services, tenure vs charges scatter, risk distribution). The key static charts are shown here. Colour is used "
  "the same way throughout: <b>blue = stayed</b>, <b>orange = churned or churn rate</b>, and the dashed grey line is "
  "the overall churn rate of 26.5%.")
H2("4.1 Descriptive statistics")
table([
    ["Measure", "Stayed (n = 5,174)", "Churned (n = 1,869)"],
    ["Tenure, median (months)", "38", "10"],
    ["Monthly charge, mean / median", "$61.27 / $64.43", "$74.44 / $79.65"],
    ["Monthly charge, standard deviation", "$31.09", "$24.67"],
    ["Total charges, median", "$1,679.52", "$703.55"],
], [0.44, 0.28, 0.28])
P("Churned customers are newer and pay more per month. Their total charges are lower only because they left "
  "early.")

H2("4.2 Q1: Churn by contract type")
figure("03_churn_by_contract.png",
       "Figure 1 (Seaborn). Churn rate by contract type, with customer counts.", 0.82)
P("<b>Pattern:</b> 42.7% of month-to-month customers churned, against 11.3% on one-year and 2.8% on two-year "
  "contracts. Month-to-month is also the largest group (55% of customers) and accounts for 88.6% of all churners. "
  "<b>Business meaning:</b> moving customers onto longer contracts is the most promising lever.")

H2("4.3 Q2: When in their tenure do customers leave?")
figure("04_churn_by_tenure_month.png",
       "Figure 2 (Matplotlib). Churn rate for each month of tenure, with a 6-month rolling average.", 0.95)
P("<b>Pattern:</b> 62% of customers with one month of tenure churned, and the rate stays around 47–52% "
  "through months 2–5. Across the first year it is 47.4%, falling steadily to 6.6% for customers with 61–72 "
  "months. <b>Business meaning:</b> the first three months are where retention effort pays off most.")

H2("4.4 Q3: Do churners pay more?")
figure("06_monthly_charges.png",
       "Figure 3 (Seaborn + Matplotlib). Monthly charges by churn status (left) and churn rate by price band "
       "(right).", 0.98)
P("<b>Pattern:</b> churners' median bill is $80, against $64 for stayers. Churn rises from 10.9% for plans up to "
  "$35 to 37.8% at $70–90, then dips to 32.8% above $90. <b>Business meaning:</b> the customers who leave are "
  "among the most valuable. Price and fibre service overlap, which Section 6 separates.")

H2("4.5 Q4: Which services and payment methods are linked to churn?")
table([
    ["Group", "Churn rate", "Group", "Churn rate"],
    ["Fibre optic", "41.9%", "Electronic check", "45.3%"],
    ["DSL", "19.0%", "Mailed check", "19.1%"],
    ["No internet", "7.4%", "Bank transfer (automatic)", "16.7%"],
    ["Online security: with / without*", "14.6% / 41.8%", "Credit card (automatic)", "15.2%"],
    ["Tech support: with / without*", "15.2% / 41.6%", "Paperless billing: yes / no", "33.6% / 16.3%"],
    ["Streaming TV: with / without*", "30.1% / 33.5%", "Senior citizen: yes / no", "41.7% / 23.6%"],
], [0.3, 0.17, 0.33, 0.2])
P("* Among internet customers only (add-ons require internet).", "small")
GAP(4)
figure("09_contract_internet_heatmap.png",
       "Figure 4 (Seaborn). Churn rate by contract and internet service combined.", 0.72)
P("<b>Pattern:</b> fibre-optic and electronic-check customers churn at more than 40%. Online security and tech "
  "support are linked to churn of about a third the rate, while streaming add-ons make little difference. "
  "Combining factors, <b>month-to-month fibre customers churn at 54.6%</b>, and within fibre a two-year contract "
  "brings this down to 7.2%. <b>Business meaning:</b> fibre's high churn despite being the premium service "
  "suggests a value-for-money or service-quality issue worth investigating.")
figure("10_customer_profile.png",
       "Figure 5 (Matplotlib). Churn rate by customer profile.", 0.98)
P("Seniors and customers without a partner or dependents churn more. <b>Gender makes no difference</b> "
  "(26.9% vs 26.2%), so it should not be used for targeting.")

H2("4.6 Relationships")
figure("11_correlation_heatmap.png",
       "Figure 6 (Seaborn). Correlation between numeric features.", 0.6)
P("Tenure has the strongest link with churn (r = −0.35), and monthly charges a weaker positive one (r = 0.19). "
  "Tenure and total charges are strongly correlated (0.83) because total ≈ tenure × monthly charge, so only one "
  "of them was used in the model. The interactive scatter of tenure vs monthly charges (notebook and dashboard) "
  "shows churners clustering among <b>new, high-paying customers</b>. Customers with 12 months or less and "
  "$70+ a month are only 12.5% of the base, but 68.1% of them churned and they make up 32% of all churners.")

# ============================================================================= 5. STATISTICS
H1("5. Statistical analysis")
P("The EDA showed large differences between groups. Hypothesis tests check whether they are real or could be "
  "chance, at the 5% significance level (α = 0.05).")
table([
    ["Test", "Hypotheses", "Result", "Conclusion"],
    ["Chi-square test of independence: contract vs churn",
     "H0: contract and churn are independent<br/>H1: they are related",
     "χ² = 1184.6, df = 2, p &lt; 0.001<br/>Cramér's V = 0.41",
     "Reject H0. Strong relationship. Assumption met (smallest expected count 391)."],
    ["Welch's t-test: monthly charges, churned vs stayed",
     "H0: equal mean charges<br/>H1: means differ",
     "t = 18.4, p &lt; 0.001<br/>Difference $13.18 (95% CI $11.77–$14.58)<br/>Cohen's d = 0.45",
     "Reject H0. Churners pay more; small-to-medium effect. Confirmed by Mann-Whitney U (p &lt; 0.001)."],
    ["95% confidence interval for churn rate", "–",
     "Overall 25.5%–27.6%<br/>Month-to-month 41.2%–44.3%<br/>Two-year 2.0%–3.6%",
     "Contract intervals do not overlap."],
], [0.22, 0.24, 0.28, 0.26])
H2("5.1 Why these methods")
bullets([
    "<b>Chi-square</b> because contract and churn are both categorical. <b>Cramér's V</b> is reported because, with "
    "7,043 customers, even tiny differences can be 'significant'. The effect size shows whether a difference matters.",
    "<b>Welch's t-test</b> because Levene's test showed unequal variances (p &lt; 0.001). Charges are not normally "
    "distributed, but with samples of 1,869 and 5,174 the Central Limit Theorem makes the t-test valid, and the "
    "non-parametric Mann-Whitney test agrees.",
    "<b>Probability:</b> P(churn) = 26.5%, but P(churn | month-to-month) = 42.7% and P(churn | two-year) = 2.8%, "
    "a relative risk of about 15×.",
])
H2("5.2 Screening all factors")
P("A chi-square test on all 17 categorical factors, with a Bonferroni correction for multiple testing, found "
  "15 significant. The strongest are <b>contract (V = 0.41), tenure group (0.35), internet service (0.32) and "
  "payment method (0.30)</b>. <b>Gender (p = 0.49) and phone service (p = 0.34) are not significant.</b>")
figure("13_churn_confidence_intervals.png",
       "Figure 7 (Matplotlib). Churn rate by contract with 95% confidence intervals.", 0.85)

# ============================================================================= 6. MODEL
H1("6. Predictive analysis")
H2("6.1 Approach")
P("Churn is a yes/no outcome, so this is a <b>binary classification</b> problem. Two models were compared, as "
  "planned: <b>logistic regression</b> (interpretable coefficients and a probability for each customer) and a "
  "<b>decision tree</b> (if-then rules that are easy to explain). <b>Recall</b> was the main metric, because missing a "
  "customer who is about to leave costs far more than contacting one who would have stayed.")
bullets([
    "<b>Features:</b> 18 (tenure, monthly charges and 16 categorical). TotalCharges and the engineered summary "
    "columns were left out to avoid duplicated information.",
    "<b>Split:</b> stratified 80/20 (5,634 train / 1,409 test), both with 26.5% churn.",
    "<b>Preprocessing</b> (one-hot encoding, scaling) inside a scikit-learn Pipeline, so nothing is learned from "
    "the test data.",
    "<b>Class imbalance</b> handled with class_weight = 'balanced'. A baseline that predicts 'nobody churns' is "
    "73.5% accurate but finds 0% of churners, which shows why accuracy alone is misleading.",
    "<b>Decision tree</b> tuned with 5-fold cross-validated grid search (best: max depth 8, min 50 customers per "
    "leaf).",
])
H2("6.2 Results on unseen test data")
table([
    ["Model", "Recall", "Precision", "F1", "ROC-AUC", "Accuracy", "CV ROC-AUC"],
    ["Logistic regression (chosen)", "77.5%", "50.8%", "0.614", "0.839", "74.1%", "0.845"],
    ["Decision tree", "79.7%", "52.0%", "0.629", "0.836", "75.1%", "0.833"],
    ["Baseline (always 'stay')", "0%", "–", "–", "0.5", "73.5%", "–"],
], [0.31, 0.1, 0.11, 0.09, 0.11, 0.12, 0.16])
figure("14_confusion_matrices.png",
       "Figure 8 (Seaborn). Confusion matrices on the 1,409 test customers.", 0.92)
P("<b>Both models beat the 70% recall target.</b> Logistic regression was chosen: it has almost the same recall, "
  "a higher cross-validated ROC-AUC (0.845 vs 0.833) and F1, and coefficients that explain each prediction. About "
  "half of the flagged customers are false alarms. Since a retention call costs far less than a lost customer, "
  "this trade-off is acceptable. A threshold table in the notebook shows that a lower cut-off (0.4) finds 85.8% of "
  "churners but flags almost half of all customers.")
figure("16_odds_ratios.png",
       "Figure 9 (Matplotlib). Logistic regression odds ratios (above 1× raises churn odds).", 0.92)
P("<b>Interpretation:</b> holding other factors equal, a month-to-month customer has about <b>4× the churn odds</b> "
  "of a two-year customer (1.72 ÷ 0.41). Fibre optic raises the odds 2.38×. Each extra ~25 months of tenure roughly "
  "halves them (0.47×). Online security (0.70×) and tech support (0.75×) lower them. The decision tree agrees: "
  "its first split is month-to-month contract (57% of importance), followed by tenure and fibre. Its highest-risk "
  "rule is <i>month-to-month + fibre + 13 months or less</i>.")
H2("6.3 Q5: Which current customers to contact first")
P("Every customer was scored by a model that had not seen them in training (5-fold cross-validated "
  "predictions). Of the 5,174 current customers:")
table([
    ["Risk tier", "Probability", "Current customers", "Monthly revenue", "Actual churn rate in tier*"],
    ["High", "≥ 70%", "650", "$52,632", "62.8%"],
    ["Medium", "50–70%", "728", "$50,586", "34.6%"],
    ["Low", "&lt; 50%", "3,796", "$213,768", "9.2%"],
], [0.14, 0.15, 0.22, 0.2, 0.29])
P("* Across all customers, showing that the tiers separate risk well. The ranked list is saved as "
  "data/processed/at_risk_customers.csv and shown in the dashboard. The top-ranked current customers all share "
  "one profile: month-to-month, fibre optic, electronic check, no security or tech support, under 20 months of "
  "tenure.", "small")
GAP(4)
H2("6.4 Model limitations")
bullets([
    "Moderate precision (about 0.5): suitable for low-cost actions, not expensive offers to everyone flagged.",
    "Trained on one snapshot, so it should be retrained regularly as prices and behaviour change.",
    "No data on complaints, network quality or competitor offers, which are likely churn causes.",
    "Coefficients show association, not cause.",
])

# ============================================================================= 7. DASHBOARD
H1("7. Interactive dashboard")
P("A Streamlit dashboard (dashboard/app.py, run with <i>streamlit run dashboard/app.py</i>) presents the results "
  "for non-technical users.")
table([
    ["Part", "What it shows"],
    ["Header and KPIs", "Project title, short overview, and five KPIs: customers, churn rate (vs overall), monthly "
                        "revenue lost, average monthly charge, high-risk current customers"],
    ["Sidebar filters", "Contract, internet service, payment method, tenure range, senior citizen. Every KPI and "
                        "chart updates."],
    ["Overview tab", "Churn rate by contract, tenure, internet service and payment method (interactive Plotly)"],
    ["Churn drivers tab", "Monthly charges, add-on services, contract × internet heatmap, tenure vs charges "
                          "scatter"],
    ["At-risk customers tab", "Risk tiers with revenue, probability distribution, sortable contact list with CSV "
                              "download"],
    ["Predict a customer tab", "Form for a customer's details: churn probability gauge plus suggested retention "
                               "actions"],
    ["Key findings tab", "Findings, recommendations and limitations in plain language"],
], [0.25, 0.75])
P("<b>Testing:</b> the dashboard was tested with Streamlit's automated testing tool. Tests covered the default "
  "view, narrow filters (month-to-month + fibre: 2,128 customers, 54.6% churn, matching the notebook), no-internet "
  "and empty selections (handled with messages instead of errors), and predictions for a high-risk profile (83.7%) "
  "and a low-risk profile (5.7%).")

# ============================================================================= 8. INSIGHTS
H1("8. Insights, recommendations and limitations")
H2("8.1 Key findings and business implications")
table([
    ["#", "Finding", "Evidence", "Business implication"],
    ["1", "Contract type is the strongest churn factor",
     "42.7% month-to-month vs 2.8% two-year; V = 0.41; 4× odds in the model",
     "Contract length is the main lever; month-to-month customers need the most attention"],
    ["2", "Churn is concentrated in the first year",
     "47.4% at 0–12 months vs 6.6% at 61–72; 62% at month 1",
     "Early experience decides loyalty; customers who stay past year one tend to stay for years"],
    ["3", "Churners are higher-paying customers",
     "+$13/month on average (p &lt; 0.001); 37.8% churn at $70–90",
     "Churn removes the most valuable revenue: $139k/month, 30.5% of the total"],
    ["4", "Fibre optic customers churn most despite paying most",
     "41.9% churn; 2.38× odds even after accounting for price",
     "Possible service-quality or value problem with fibre"],
    ["5", "Security and tech support are linked to staying",
     "≈15% churn with vs ≈42% without (internet customers)",
     "Support-type add-ons may increase 'stickiness'"],
    ["6", "Manual payment is linked to churn",
     "Electronic check 45.3% vs automatic methods ≈16%",
     "Payment friction or low commitment; an easy target for action"],
    ["7", "A clear high-risk group can be identified in advance",
     "650 high-risk current customers; 62.8% actual churn in that tier",
     "Retention budget can be focused instead of spread across everyone"],
], [0.04, 0.27, 0.34, 0.35])

H2("8.2 Recommendations")
P("Each recommendation is tied to a figure from the analysis. The potential impact figures are <b>illustrative</b>: "
  "they assume a share of churners could be retained, which would need to be tested.")
table([
    ["#", "Recommendation", "Backed by", "How it helps"],
    ["1", "<b>Contract upgrade offer:</b> discount or perks (e.g. one free month) for moving from month-to-month to "
          "a 1- or 2-year contract, targeted at fibre customers first",
     "42.7% vs 11.3% / 2.8% churn; month-to-month fibre 54.6%",
     "Month-to-month churners paid $120,847/month. Keeping 10% of them would protect about $12,000/month."],
    ["2", "<b>First-90-days onboarding programme:</b> welcome call, first-bill walk-through and a check-in at "
          "month 2–3",
     "62% churn at month 1; 47.4% in first year",
     "First-year churners paid $68,954/month. Early contact addresses problems before customers decide to leave."],
    ["3", "<b>Bundle online security and tech support into fibre plans</b>, or offer them free for 3 months",
     "≈15% vs ≈42% churn with/without; 971 churners were fibre customers with neither",
     "Raises engagement for the highest-churn service. It also gives the company a reason to contact fibre "
     "customers about service quality."],
    ["4", "<b>Automatic payment incentive:</b> small monthly discount for switching from electronic check",
     "45.3% vs ≈16% churn; 1,294 current customers still pay by e-check",
     "Low-cost and easy to run. Removes monthly payment friction."],
    ["5", "<b>Monthly at-risk outreach</b> using the model's ranked list, starting with the high tier",
     "650 high-risk customers worth $52,632/month; 62.8% tier churn rate",
     "Focuses limited retention budget where it is most likely to matter."],
], [0.04, 0.36, 0.28, 0.32])
P("<b>How to measure success:</b> run each offer on a random half of the targeted customers first (an A/B test) "
  "and compare churn after 3–6 months. This also tests whether the links found here are causal.")

H2("8.3 Limitations and assumptions")
bullets([
    "<b>Fictional data:</b> IBM sample data for a made-up company. The method transfers to real data; the exact "
    "numbers do not.",
    "<b>Single snapshot:</b> the data shows what is <i>linked</i> to churn, not what <i>causes</i> it. For example, "
    "customers who already plan to stay may choose two-year contracts.",
    "<b>Missing variables:</b> no complaints, support calls, network outages, competitor prices or customer "
    "satisfaction, which are likely important drivers.",
    "<b>Assumption in cleaning:</b> the 11 blank total charges were treated as 0, because all 11 customers had "
    "tenure 0.",
    "<b>Assumption in recoding:</b> 'No internet service' was treated as 'No' for add-ons. Internet status is kept "
    "in InternetService.",
    "<b>Model:</b> precision is about 0.5, and the model must be retrained over time. Current-customer scores show "
    "similarity to past churners, not certainty.",
    "<b>Recommendation impact</b> figures are illustrative and should be confirmed with controlled tests.",
])

# ============================================================================= 9. CONCLUSION
H1("9. Conclusion")
P("This project carried out an end-to-end analysis of customer churn: defining the problem, cleaning the data, "
  "exploring it through 18 visualisations, testing the main relationships statistically, building and evaluating "
  "a predictive model, and presenting the results in an interactive dashboard. The answer to the business problem "
  "is clear. <b>Churn is concentrated among new, month-to-month, fibre-optic customers who pay by electronic check "
  "and do not use support add-ons.</b> The company can identify these customers in advance (77.5% recall) and act "
  "on five specific, evidence-based recommendations. The most important next step is to test those actions on a "
  "small group, and to add complaint and network-quality data so that causes, not just links, can be "
  "established.")

H1("References")
bullets([
    "IBM. <i>Telco Customer Churn</i> sample dataset. Kaggle: "
    "https://www.kaggle.com/datasets/blastchar/telco-customer-churn",
    "IBM. telco-customer-churn-on-icp4d (GitHub repository). https://github.com/IBM/telco-customer-churn-on-icp4d",
    "Python libraries: pandas, NumPy, Matplotlib, Seaborn, Plotly, SciPy, scikit-learn, Streamlit.",
    "Saylani IT Academy. <i>Data Analytics with Python: Final Capstone Project, Student Task Sheet</i>.",
], "small")


# ----------------------------------------------------------------------------- page decoration & build
def on_page(canvas, doc):
    if doc.page == 1:
        return
    canvas.saveState()
    canvas.setFont("Arial", 8)
    canvas.setFillColor(INK2)
    canvas.drawString(2.2 * cm, 1.3 * cm, f"Customer Churn Analysis · {AUTHOR}")
    canvas.drawRightString(A4[0] - 2.2 * cm, 1.3 * cm, f"Page {doc.page}")
    canvas.setStrokeColor(RULE)
    canvas.line(2.2 * cm, 1.65 * cm, A4[0] - 2.2 * cm, 1.65 * cm)
    canvas.restoreState()


doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm,
                        topMargin=2 * cm, bottomMargin=2.2 * cm, title="Customer Churn Analysis",
                        author=AUTHOR, subject="Data Analytics with Python: Final Capstone Report")
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print("Saved", OUT)
