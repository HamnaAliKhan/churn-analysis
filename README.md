# Customer Churn Analysis

Final Capstone for Data Analytics with Python, Saylani IT Academy. Author: Hamna Ali Khan.

**Live dashboard:** https://telco-customer-churn-analysis-dashboard.streamlit.app/

## Dataset
- **Name:** Telco Customer Churn (IBM sample data)
- **Source:** Kaggle, https://www.kaggle.com/datasets/blastchar/telco-customer-churn
  (also published by IBM: https://github.com/IBM/telco-customer-churn-on-icp4d)
- **Obtained:** downloaded as CSV on 29 Dec 2026, stored unchanged in `data/raw/`
- **Size:** 7,043 rows (one per customer) × 21 columns
- **Cleaned version:** `data/processed/telco_churn_clean.csv` (7,043 × 27, includes engineered features)

## Folder structure
```
data/raw/            original dataset (never edited)
data/processed/      cleaned, analysis-ready dataset
notebooks/           churn_analysis.ipynb (cleaning, EDA, statistics, model)
dashboard/           Streamlit app
models/              saved model
reports/             project report (PDF) and the script that builds it
reports/figures/     exported charts (PNG) and interactive charts (HTML)
.streamlit/          dashboard theme (colours and fonts)
```

## Results at a glance
- Overall churn rate: **26.5%** (1,869 of 7,043 customers); churned customers paid **$139k/month** (30.5% of revenue)
- Month-to-month contracts churn at **42.7%** vs **2.8%** for two-year contracts (chi-square p < 0.001)
- Churners pay about **$13/month more** on average (Welch t-test p < 0.001)
- Logistic regression finds **77.5%** of churners on unseen test data (target: 70%)
- **650** current customers flagged as high risk

Full write-up: `reports/Customer_Churn_Analysis_Report.pdf`

## How to run
```
pip install -r requirements.txt
jupyter notebook notebooks/churn_analysis.ipynb
streamlit run dashboard/app.py
python reports/build_report.py   # rebuild the PDF report
```
