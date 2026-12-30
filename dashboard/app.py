"""
Customer Churn Dashboard: Telco Customer Churn
Hamna Ali Khan, Saylani IT Academy, Data Analytics with Python, Final Capstone

Run from the project folder:   streamlit run dashboard/app.py
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ----------------------------------------------------------------------------- paths & constants
ROOT = Path(__file__).resolve().parent.parent
CLEAN_PATH = ROOT / "data" / "processed" / "telco_churn_clean.csv"
SCORES_PATH = ROOT / "data" / "processed" / "customer_risk_scores.csv"
MODEL_PATH = ROOT / "models" / "churn_model.joblib"

STAY, CHURN, GREY = "#2a78d6", "#eb6834", "#a3a29b"
TIER_COLORS = {"Low": "#86b6ef", "Medium": "#f6b393", "High": CHURN}
CONTRACTS = ["Month-to-month", "One year", "Two year"]
TENURE_GROUPS = ["0-12", "13-24", "25-36", "37-48", "49-60", "61-72"]
ADDONS = ["OnlineSecurity", "TechSupport", "OnlineBackup", "DeviceProtection", "StreamingTV", "StreamingMovies"]

st.set_page_config(page_title="Customer Churn Dashboard", page_icon=str(ROOT / "dashboard" / "assets" / "favicon.png"),
                   layout="wide")

# Slider styling: thicker rounded track, white handle with a soft mint ring, pill-shaped value labels
st.markdown("""
<style>
[data-testid="stSlider"] .react-aria-SliderTrack > div {
    height: 6px !important;
    border-radius: 999px !important;
}
[data-testid="stSlider"] .react-aria-SliderThumb {
    width: 20px !important;
    height: 20px !important;
    background: #ffffff !important;
    border: 3px solid #7dd3c0 !important;
    box-shadow: 0 0 0 4px rgba(125, 211, 192, 0.25), 0 2px 6px rgba(0, 0, 0, 0.25) !important;
    transition: box-shadow 0.15s ease;
}
[data-testid="stSlider"] .react-aria-SliderThumb:hover,
[data-testid="stSlider"] .react-aria-SliderThumb[data-dragging] {
    box-shadow: 0 0 0 8px rgba(125, 211, 192, 0.35), 0 2px 6px rgba(0, 0, 0, 0.25) !important;
}
[data-testid="stSliderThumbValue"] {
    background: #e8f8f4;
    color: #13263f !important;
    font-weight: 600;
    padding: 1px 8px;
    border-radius: 999px;
}
[data-testid="stSliderTickBar"] {
    opacity: 0.75;
}

/* Main area: soft mesh of mint, sky blue, lavender and peach instead of plain white */
[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(at 0% 0%,    #d6f3ec 0px, transparent 55%),
        radial-gradient(at 100% 0%,  #dce8fb 0px, transparent 55%),
        radial-gradient(at 100% 100%, #fde6d8 0px, transparent 55%),
        radial-gradient(at 0% 100%,  #ebe3fb 0px, transparent 55%),
        #f7f9fc;
    background-attachment: fixed;
}
[data-testid="stHeader"] {
    background: transparent;
}
/* Charts and tables sit on white cards so they stay easy to read */
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"] {
    background: rgba(255, 255, 255, 0.92);
    border-radius: 14px;
    padding: 8px;
    box-shadow: 0 2px 12px rgba(19, 38, 63, 0.07);
}
/* KPI tiles and the prediction form as frosted cards */
[data-testid="stForm"] {
    background: rgba(255, 255, 255, 0.7);
    border-radius: 14px;
}
[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.65);
    border-radius: 14px;
    padding: 8px 10px;
    box-shadow: 0 1px 8px rgba(19, 38, 63, 0.05);
}
[data-testid="stMetricValue"] {
    font-size: 1.9rem;
}
</style>
""", unsafe_allow_html=True)


# ----------------------------------------------------------------------------- data
@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(CLEAN_PATH)
    scores = pd.read_csv(SCORES_PATH, usecols=["customerID", "ChurnProbability", "RiskTier"])
    df = df.merge(scores, on="customerID", how="left")
    df["Contract"] = pd.Categorical(df["Contract"], CONTRACTS, ordered=True)
    df["TenureGroup"] = pd.Categorical(df["TenureGroup"], TENURE_GROUPS, ordered=True)
    df["Status"] = df["Churn"].map({"No": "Stayed", "Yes": "Churned"})
    return df


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


df_all = load_data()
OVERALL_RATE = df_all["ChurnFlag"].mean()


def rate_table(data: pd.DataFrame, col: str) -> pd.DataFrame:
    return (data.groupby(col, observed=True)["ChurnFlag"]
                .agg(churn_rate="mean", customers="size", churned="sum").reset_index())


def style(fig, height=360):
    fig.update_layout(template="simple_white", height=height, margin=dict(l=10, r=10, t=50, b=10),
                      font=dict(size=13, family="Inter, sans-serif"),
                      title_font=dict(size=15, family="Poppins, Inter, sans-serif"),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    fig.update_xaxes(gridcolor="#ecebe8")
    fig.update_yaxes(gridcolor="#ecebe8")
    return fig


def rate_bar(data, col, title, horizontal=False, order=None):
    t = rate_table(data, col)
    if order is not None:
        t = t.set_index(col).reindex([o for o in order if o in set(t[col])]).reset_index()
    hover = "<b>%{customdata[2]}</b><br>Churn rate: %{customdata[3]:.1%}<br>" \
            "Churned: %{customdata[1]:,} of %{customdata[0]:,}<extra></extra>"
    t["label"] = t[col].astype(str)
    custom = t[["customers", "churned", "label", "churn_rate"]]
    if horizontal:
        fig = go.Figure(go.Bar(x=t["churn_rate"], y=t["label"], orientation="h", marker_color=CHURN,
                               text=[f"{v:.1%}" for v in t["churn_rate"]], textposition="outside",
                               customdata=custom, hovertemplate=hover))
        fig.add_vline(x=OVERALL_RATE, line_dash="dash", line_color=GREY)
        fig.update_xaxes(tickformat=".0%", range=[0, max(0.6, t["churn_rate"].max() * 1.25)])
    else:
        fig = go.Figure(go.Bar(x=t["label"], y=t["churn_rate"], marker_color=CHURN,
                               text=[f"{v:.1%}" for v in t["churn_rate"]], textposition="outside",
                               customdata=custom, hovertemplate=hover))
        fig.add_hline(y=OVERALL_RATE, line_dash="dash", line_color=GREY)
        fig.update_yaxes(tickformat=".0%", range=[0, max(0.6, t["churn_rate"].max() * 1.25)])
    fig.update_layout(title=title, showlegend=False)
    return style(fig)


# ----------------------------------------------------------------------------- sidebar filters
st.sidebar.header("Filters")
st.sidebar.caption("Click an option to switch it on or off. Every number and chart updates to match "
                   "the customers selected here.")

PAYMENTS = sorted(df_all["PaymentMethod"].unique())
contracts = st.sidebar.pills("Contract type", CONTRACTS, selection_mode="multi", default=CONTRACTS,
                             key="f_contract")
internets = st.sidebar.pills("Internet service", ["DSL", "Fiber optic", "No"], selection_mode="multi",
                             default=["DSL", "Fiber optic", "No"],
                             format_func=lambda x: "No internet" if x == "No" else x,
                             key="f_internet")
payments = st.sidebar.pills("Payment method", PAYMENTS, selection_mode="multi", default=PAYMENTS,
                            key="f_payment")
tenure_range = st.sidebar.slider("Tenure (months)", 0, 72, (0, 72), key="f_tenure")
senior = st.sidebar.radio("Senior citizen", ["All", "Yes", "No"], horizontal=True, key="f_senior")


def reset_filters():
    for k in ["f_contract", "f_internet", "f_payment", "f_tenure", "f_senior"]:
        st.session_state.pop(k, None)


st.sidebar.button("Reset all filters", on_click=reset_filters)

df = df_all[
    df_all["Contract"].isin(contracts)
    & df_all["InternetService"].isin(internets)
    & df_all["PaymentMethod"].isin(payments)
    & df_all["tenure"].between(*tenure_range)
]
if senior != "All":
    df = df[df["SeniorCitizen"] == senior]

st.sidebar.markdown("---")
st.sidebar.caption("Data: IBM Telco Customer Churn sample dataset (Kaggle), 7,043 customers, "
                   "one snapshot. Fictional company.")

# ----------------------------------------------------------------------------- header
st.title("Customer Churn Dashboard")
st.markdown(
    "A telecom company is losing about **one in four customers**. This dashboard shows **who is leaving, "
    "what they have in common, and which current customers to contact first**. Use the filters on the left "
    "to explore any customer group."
)

if df.empty:
    st.warning("No customers match these filters. Widen the selection in the sidebar.")
    st.stop()

# ----------------------------------------------------------------------------- KPIs
rate = df["ChurnFlag"].mean()
lost_revenue = df.loc[df["ChurnFlag"] == 1, "MonthlyCharges"].sum()
current = df[df["ChurnFlag"] == 0]
high_risk = current[current["RiskTier"] == "High"]

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Customers", f"{len(df):,}",
          help="Customers matching the filters")
k2.metric("Churn rate", f"{rate:.1%}",
          delta=f"{(rate - OVERALL_RATE) * 100:+.1f} pts vs all customers" if len(df) < len(df_all) else None,
          delta_color="inverse",
          help="Share of these customers who left")
k3.metric("Monthly revenue lost", f"${lost_revenue:,.0f}",
          help="Sum of the monthly charges of customers who left")
k4.metric("Avg monthly charge", f"${df['MonthlyCharges'].mean():.2f}")
k5.metric("High-risk current customers", f"{len(high_risk):,}",
          help="Customers still with the company whose predicted churn probability is 70% or more")

# ----------------------------------------------------------------------------- tabs
tab_overview, tab_drivers, tab_risk, tab_predict, tab_findings = st.tabs(
    ["Overview", "Churn drivers", "At-risk customers", "Predict a customer", "Key findings"])

# --- Overview -----------------------------------------------------------------
with tab_overview:
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(rate_bar(df, "Contract", "Churn rate by contract type", horizontal=True,
                                 order=CONTRACTS), width="stretch")
        st.caption("Dashed line = overall churn rate (26.5%). Month-to-month customers leave far more often.")
    with c2:
        st.plotly_chart(rate_bar(df, "TenureGroup", "Churn rate by tenure (months with the company)",
                                 order=TENURE_GROUPS), width="stretch")
        st.caption("Risk is highest in the first year and falls the longer a customer stays.")

    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(rate_bar(df, "InternetService", "Churn rate by internet service", horizontal=True),
                        width="stretch")
    with c4:
        st.plotly_chart(rate_bar(df, "PaymentMethod", "Churn rate by payment method", horizontal=True),
                        width="stretch")
    st.caption("Fibre-optic and electronic-check customers churn the most. Hover over any bar for customer counts.")

# --- Drivers ------------------------------------------------------------------
with tab_drivers:
    c1, c2 = st.columns(2)
    with c1:
        fig = px.box(df, x="Status", y="MonthlyCharges", color="Status",
                     category_orders={"Status": ["Stayed", "Churned"]},
                     color_discrete_map={"Stayed": STAY, "Churned": CHURN},
                     labels={"MonthlyCharges": "Monthly charge (USD)", "Status": ""},
                     title="Monthly charges: churned vs stayed")
        fig.update_layout(showlegend=False)
        st.plotly_chart(style(fig), width="stretch")
        st.caption("Customers who left paid about $13 more per month on average (t-test, p < 0.001).")
    with c2:
        inet = df[df["InternetService"] != "No"]
        if inet.empty:
            st.info("Add-on services only apply to internet customers. Select DSL or fibre to see this chart.")
        else:
            rows = []
            for s in ADDONS:
                for has, label in [("Yes", "With service"), ("No", "Without service")]:
                    g = inet[inet[s] == has]
                    if len(g):
                        rows.append({"service": s, "group": label, "churn_rate": g["ChurnFlag"].mean(),
                                     "customers": len(g)})
            svc = pd.DataFrame(rows)
            fig = px.scatter(svc, x="churn_rate", y="service", color="group",
                             color_discrete_map={"With service": CHURN, "Without service": GREY},
                             hover_data={"customers": ":,", "churn_rate": ":.1%"},
                             labels={"churn_rate": "Churn rate", "service": "", "group": ""},
                             title="Churn with vs without each add-on (internet customers)")
            fig.update_traces(marker=dict(size=13, line=dict(color="white", width=2)))
            fig.update_xaxes(tickformat=".0%")
            fig.update_layout(legend=dict(orientation="h", y=1.12, x=0))
            st.plotly_chart(style(fig), width="stretch")
            st.caption("Online security and tech support are linked to much lower churn; streaming is not.")

    pivot = (df.pivot_table(index="Contract", columns="InternetService", values="ChurnFlag",
                            aggfunc="mean", observed=True))
    fig = px.imshow(pivot, text_auto=".1%", aspect="auto", zmin=0, zmax=0.6,
                    color_continuous_scale=["#fdf0ea", "#f6b393", CHURN, "#a8401a"],
                    labels=dict(color="Churn rate", x="Internet service", y="Contract"),
                    title="Churn rate by contract × internet service")
    fig.update_coloraxes(colorbar_tickformat=".0%")
    st.plotly_chart(style(fig, 330), width="stretch")
    st.caption("Month-to-month fibre customers are the highest-risk segment in the data.")

    fig = px.scatter(df, x="tenure", y="MonthlyCharges", color="Status", opacity=0.45,
                     category_orders={"Status": ["Stayed", "Churned"]},
                     color_discrete_map={"Stayed": STAY, "Churned": CHURN},
                     hover_data=["customerID", "Contract", "InternetService", "PaymentMethod"],
                     labels={"tenure": "Tenure (months)", "MonthlyCharges": "Monthly charge (USD)", "Status": ""},
                     title="Tenure vs monthly charge: churners cluster among new, high-paying customers")
    fig.update_traces(marker=dict(size=6))
    fig.update_layout(legend=dict(orientation="h", y=1.1, x=0))
    st.plotly_chart(style(fig, 430), width="stretch")

# --- At-risk customers -------------------------------------------------------
with tab_risk:
    st.markdown(
        "Each **current customer** (not yet churned) has a churn probability from the logistic regression model "
        "(recall 77.5% on unseen test data). **High** = 70%+, **Medium** = 50–70%, **Low** = below 50%. "
        "Start with the customers at the top of the list."
    )
    if current.empty:
        st.info("No current customers match the filters.")
    else:
        r1, r2, r3 = st.columns(3)
        for col, tier in zip([r1, r2, r3], ["High", "Medium", "Low"]):
            g = current[current["RiskTier"] == tier]
            col.metric(f"{tier} risk", f"{len(g):,} customers", f"${g['MonthlyCharges'].sum():,.0f} / month",
                       delta_color="off")

        c1, c2 = st.columns([1.3, 1])
        with c1:
            fig = px.histogram(current, x="ChurnProbability", color="RiskTier", nbins=40,
                               category_orders={"RiskTier": ["Low", "Medium", "High"]},
                               color_discrete_map=TIER_COLORS,
                               labels={"ChurnProbability": "Predicted churn probability", "RiskTier": "Risk tier"},
                               title="Churn probability of current customers")
            fig.update_traces(marker_line_color="white", marker_line_width=1)
            fig.update_layout(yaxis_title="Customers", bargap=0.02, legend=dict(orientation="h", y=1.12, x=0))
            st.plotly_chart(style(fig), width="stretch")
        with c2:
            tier_mix = (current.groupby(["Contract", "RiskTier"], observed=True).size()
                        .reset_index(name="customers"))
            fig = px.bar(tier_mix, x="customers", y="Contract", color="RiskTier", orientation="h",
                         category_orders={"RiskTier": ["High", "Medium", "Low"], "Contract": CONTRACTS},
                         color_discrete_map=TIER_COLORS, labels={"RiskTier": "Risk tier", "customers": "Customers"},
                         title="Risk tier by contract")
            fig.update_layout(legend=dict(orientation="h", y=1.12, x=0))
            st.plotly_chart(style(fig), width="stretch")

        tiers = st.pills("Show risk tiers", ["High", "Medium", "Low"], selection_mode="multi",
                         default=["High"], key="f_tiers")
        cols = ["customerID", "ChurnProbability", "RiskTier", "Contract", "tenure", "MonthlyCharges",
                "InternetService", "PaymentMethod", "OnlineSecurity", "TechSupport"]
        table = (current[current["RiskTier"].isin(tiers)]
                 .sort_values("ChurnProbability", ascending=False)[cols])
        st.dataframe(
            table, hide_index=True, width="stretch", height=380,
            column_config={
                "ChurnProbability": st.column_config.ProgressColumn("Churn probability", format="percent",
                                                                    min_value=0.0, max_value=1.0),
                "MonthlyCharges": st.column_config.NumberColumn("Monthly charge", format="$%.2f"),
                "tenure": st.column_config.NumberColumn("Tenure (months)"),
                "RiskTier": "Risk tier",
            })
        st.download_button("Download this contact list (CSV)", table.to_csv(index=False).encode(),
                           file_name="at_risk_customers.csv", mime="text/csv")

# --- Predict ------------------------------------------------------------------
with tab_predict:
    st.markdown("Enter a customer's details to estimate how likely they are to churn.")
    bundle = load_model()
    model = bundle["model"]

    with st.form("predict"):
        a, b, c = st.columns(3)
        with a:
            st.markdown("**Account**")
            contract = st.selectbox("Contract", CONTRACTS)
            tenure = st.slider("Customer tenure (months)", 0, 72, 6)
            monthly = st.slider("Customer monthly charge (USD)", 18.0, 120.0, 85.0, step=0.5)
            payment = st.selectbox("Payment method", sorted(df_all["PaymentMethod"].unique()), index=2)
            paperless = st.radio("Paperless billing", ["Yes", "No"], horizontal=True)
        with b:
            st.markdown("**Services**")
            internet = st.selectbox("Internet service", ["Fiber optic", "DSL", "No"])
            phone = st.radio("Phone service", ["Yes", "No"], horizontal=True)
            multi = st.radio("Multiple lines", ["No", "Yes"], horizontal=True)
            addon_vals = {s: st.checkbox(s, value=False, disabled=(internet == "No")) for s in ADDONS}
        with c:
            st.markdown("**Customer**")
            gender = st.radio("Gender", ["Female", "Male"], horizontal=True)
            senior_in = st.radio("Senior citizen", ["No", "Yes"], horizontal=True)
            partner = st.radio("Partner", ["No", "Yes"], horizontal=True)
            dependents = st.radio("Dependents", ["No", "Yes"], horizontal=True)
        submitted = st.form_submit_button("Estimate churn risk", type="primary")

    if submitted:
        row = {"tenure": tenure, "MonthlyCharges": monthly, "gender": gender, "SeniorCitizen": senior_in,
               "Partner": partner, "Dependents": dependents, "PhoneService": phone,
               "MultipleLines": multi if phone == "Yes" else "No", "InternetService": internet,
               "Contract": contract, "PaperlessBilling": paperless, "PaymentMethod": payment}
        row.update({s: ("Yes" if v and internet != "No" else "No") for s, v in addon_vals.items()})
        X_new = pd.DataFrame([row])[bundle["num_features"] + bundle["cat_features"]]
        p = float(model.predict_proba(X_new)[0, 1])
        tier = "High" if p >= 0.7 else "Medium" if p >= 0.5 else "Low"

        g1, g2 = st.columns([1, 1.4])
        with g1:
            fig = go.Figure(go.Indicator(
                mode="gauge+number", value=p * 100, number={"suffix": "%"},
                title={"text": f"Churn probability ({tier} risk)"},
                gauge={"axis": {"range": [0, 100]}, "bar": {"color": TIER_COLORS[tier]},
                       "steps": [{"range": [0, 50], "color": "#f4f8fd"}, {"range": [50, 70], "color": "#fdf0ea"},
                                 {"range": [70, 100], "color": "#fbe0d4"}],
                       "threshold": {"line": {"color": "#52514e", "width": 2}, "value": 50}}))
            st.plotly_chart(style(fig, 280), width="stretch")
        with g2:
            st.markdown("**Suggested actions**")
            tips = []
            if contract == "Month-to-month":
                tips.append("Offer a discounted **1- or 2-year contract** (two-year churn is 2.8% vs 42.7%).")
            if tenure <= 12:
                tips.append("New customer: schedule an **onboarding check-in** (first-year churn is 47%).")
            if internet == "Fiber optic":
                tips.append("Fibre customer: check **service quality** and value for money (fibre churn is 42%).")
            if internet != "No" and not addon_vals["OnlineSecurity"] and not addon_vals["TechSupport"]:
                tips.append("Offer **online security / tech support** free for 3 months "
                            "(churn ~15% with vs ~42% without).")
            if payment == "Electronic check":
                tips.append("Encourage **automatic payment** (16% churn vs 45% for electronic check).")
            if not tips:
                tips.append("Low-risk profile. No special action needed; keep up normal service.")
            for t in tips:
                st.markdown(f"- {t}")
            st.caption("Estimates come from a model trained on historical data. They show similarity to past "
                       "churners, not a certainty.")

# --- Findings -----------------------------------------------------------------
with tab_findings:
    st.subheader("What the analysis found (all customers)")
    f1, f2, f3 = st.columns(3)
    f1.metric("Month-to-month churn", "42.7%", "vs 2.8% on two-year contracts", delta_color="off")
    f2.metric("First-year churn", "47.4%", "vs 6.6% after 5+ years", delta_color="off")
    f3.metric("Revenue from churned customers", "$139k / month", "30.5% of the total", delta_color="off")
    st.markdown("""
**Key findings**
1. **Contract type matters most.** Month-to-month customers churn 15× more than two-year customers
   (chi-square p < 0.001, strong effect).
2. **The first year is the danger window.** Almost half of customers in their first 12 months leave.
3. **Churners pay more:** about \\$13 a month more on average (t-test p < 0.001).
4. **Fibre optic (42%) and electronic check (45%)** customers churn the most.
5. **Online security and tech support** are linked to churn of about 15%, against about 42% without them.
6. **Highest-risk segment:** month-to-month + fibre + electronic check, with 60% churn.

**Recommendations**
1. **Move month-to-month customers to longer contracts** with a discount or perks for 1–2 year commitments.
2. **Run a first-90-days onboarding programme:** welcome call, first-bill review and a check-in at month 2–3.
3. **Bundle online security and tech support into fibre plans,** or offer them free for the first months.
4. **Promote automatic payment** with a small discount for switching from electronic check.
5. **Use the at-risk list** (At-risk customers tab) every month to contact high-risk customers first.

**Limitations:** the data is one snapshot of a fictional company. It shows what is *linked* to churn, not what
*causes* it, and it has no data on complaints, network quality or competitor offers.
""")
