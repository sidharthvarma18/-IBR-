import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="IBR Dashboard — Credit Card Behaviour | India & UAE",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Load Data ───────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_excel("data.xlsx", sheet_name="Sheet1", nrows=100)
    df.columns = ["Bank", "Country", "Year", "Annual_Spends", "Cards_in_Force",
                  "Receivables", "Yield_Rate", "Fee_Commission"]
    df = df.dropna(subset=["Bank", "Country", "Year"])
    df["Year"] = df["Year"].astype(int)
    return df

df = load_data()
india_df = df[df["Country"] == "India"].copy()
uae_df   = df[df["Country"] == "UAE"].copy()

# ─── Sidebar ─────────────────────────────────────────────────────────────────
st.sidebar.image("https://img.icons8.com/fluency/96/bank-card-front-side.png", width=80)
st.sidebar.title("IBR Dashboard")
st.sidebar.caption("Sidharth Varma | MS25GF020\nSP Jain School of Global Management")
st.sidebar.markdown("---")

page = st.sidebar.radio("Navigate", [
    "🏠 Overview",
    "📊 Descriptive Statistics",
    "📈 Trend Analysis",
    "🔗 Correlation & Regression",
    "🏦 Bank-wise Deep Dive",
    "🌍 India vs UAE Comparison"
])

year_range = st.sidebar.slider("Year Range", 2016, 2025, (2016, 2025))
df_filtered = df[(df["Year"] >= year_range[0]) & (df["Year"] <= year_range[1])]
india_f = df_filtered[df_filtered["Country"] == "India"]
uae_f   = df_filtered[df_filtered["Country"] == "UAE"]

st.sidebar.markdown("---")
st.sidebar.markdown("**Research Topic**")
st.sidebar.info("Influence of Credit Card Rates & Rewards on Consumer Financial Behaviour in UAE & India")

# ─── Colour palette ──────────────────────────────────────────────────────────
INDIA_COLOR = "#FF6B35"
UAE_COLOR   = "#2EC4B6"
BANKS_INDIA = {"HDFC Bank": "#1f77b4", "ICICI Bank": "#ff7f0e",
               "SBI Card": "#2ca02c", "Axis Bank": "#d62728",
               "Kotak Mahindra Bank": "#9467bd"}
BANKS_UAE   = {"Emirates NBD": "#8c564b", "FAB": "#e377c2",
               "ADCB": "#7f7f7f", "Mashreq Bank": "#bcbd22",
               "Dubai Islamic Bank": "#17becf"}


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 1: OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════
if page == "🏠 Overview":
    st.title("💳 Credit Card Financial Behaviour Dashboard")
    st.markdown("### India & UAE | 2016–2025 | 100 Bank-Year Observations")
    st.markdown("---")

    col1, col2, col3, col4, col5 = st.columns(5)
    total_spends = df_filtered["Annual_Spends"].sum()
    avg_rate     = df_filtered["Yield_Rate"].mean()
    total_recv   = df_filtered["Receivables"].sum()
    total_fee    = df_filtered["Fee_Commission"].sum()
    obs          = len(df_filtered)

    col1.metric("📋 Observations", f"{obs}")
    col2.metric("💸 Total Spends (INR Cr)", f"{total_spends:,.0f}")
    col3.metric("📉 Avg. Interest Rate", f"{avg_rate:.1f}%")
    col4.metric("🏦 Total Receivables (Cr)", f"{total_recv:,.0f}")
    col5.metric("💰 Total Fee Income (Cr)", f"{total_fee:,.0f}")

    st.markdown("---")
    col_l, col_r = st.columns(2)

    with col_l:
        st.subheader("Annual Spends Growth — All Banks")
        pivot = df_filtered.groupby(["Year", "Country"])["Annual_Spends"].sum().reset_index()
        fig = px.bar(pivot, x="Year", y="Annual_Spends", color="Country",
                     color_discrete_map={"India": INDIA_COLOR, "UAE": UAE_COLOR},
                     barmode="group", labels={"Annual_Spends": "Annual Spends (INR Cr)"},
                     template="plotly_dark")
        st.plotly_chart(fig, use_container_width=True)

    with col_r:
        st.subheader("Market Share by Country (Spends)")
        share = df_filtered.groupby("Country")["Annual_Spends"].sum().reset_index()
        fig2 = px.pie(share, names="Country", values="Annual_Spends",
                      color="Country",
                      color_discrete_map={"India": INDIA_COLOR, "UAE": UAE_COLOR},
                      hole=0.4, template="plotly_dark")
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("📌 Research Context")
    c1, c2, c3 = st.columns(3)
    c1.info("**H1:** Consumer spending is driven more by reward salience than interest rates in both markets.")
    c2.warning("**H2:** Mid-sized banks use reward-heavy products to acquire & retain customers.")
    c3.success("**H3:** Premium benefits face sustainability limits, pushing cross-subsidisation strategies.")


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 2: DESCRIPTIVE STATISTICS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Descriptive Statistics":
    st.title("📊 Descriptive Statistics")
    st.markdown("---")

    market = st.radio("Select Market", ["All", "India", "UAE"], horizontal=True)
    data_map = {"All": df_filtered, "India": india_f, "UAE": uae_f}
    data = data_map[market]

    numeric_cols = ["Annual_Spends", "Cards_in_Force", "Receivables", "Yield_Rate", "Fee_Commission"]
    desc = data[numeric_cols].describe().T
    desc.columns = ["Count", "Mean", "Std Dev", "Min", "25%", "Median", "75%", "Max"]
    desc = desc.round(2)
    st.dataframe(desc.style.background_gradient(cmap="YlOrRd", axis=1), use_container_width=True)

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Distribution — Annual Spends")
        fig = px.histogram(data, x="Annual_Spends", color="Country",
                           color_discrete_map={"India": INDIA_COLOR, "UAE": UAE_COLOR},
                           nbins=20, marginal="box", template="plotly_dark",
                           labels={"Annual_Spends": "Annual Spends (INR Cr)"})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Distribution — Interest Rate (Yield)")
        fig2 = px.histogram(data, x="Yield_Rate", color="Country",
                            color_discrete_map={"India": INDIA_COLOR, "UAE": UAE_COLOR},
                            nbins=20, marginal="box", template="plotly_dark",
                            labels={"Yield_Rate": "Yield / Interest Rate (%)"})
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Fee & Commission Income — Box Plot")
        fig3 = px.box(data, x="Bank", y="Fee_Commission", color="Country",
                      color_discrete_map={"India": INDIA_COLOR, "UAE": UAE_COLOR},
                      template="plotly_dark",
                      labels={"Fee_Commission": "Fee & Commission (INR Cr)"})
        fig3.update_xaxes(tickangle=45)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.subheader("Receivables — Box Plot")
        fig4 = px.box(data, x="Bank", y="Receivables", color="Country",
                      color_discrete_map={"India": INDIA_COLOR, "UAE": UAE_COLOR},
                      template="plotly_dark",
                      labels={"Receivables": "Receivables (INR Cr)"})
        fig4.update_xaxes(tickangle=45)
        st.plotly_chart(fig4, use_container_width=True)

    st.subheader("📐 Skewness & Kurtosis")
    sk_df = pd.DataFrame({
        "Variable": numeric_cols,
        "Skewness": [data[c].skew() for c in numeric_cols],
        "Kurtosis": [data[c].kurtosis() for c in numeric_cols]
    }).round(3)
    st.dataframe(sk_df.set_index("Variable"), use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 3: TREND ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📈 Trend Analysis":
    st.title("📈 Year-on-Year Trend Analysis")
    st.markdown("---")

    metric = st.selectbox("Select Metric", {
        "Annual_Spends": "Annual Spends (INR Cr)",
        "Cards_in_Force": "Cards in Force (Crores)",
        "Receivables": "Receivables (INR Cr)",
        "Yield_Rate": "Yield / Interest Rate (%)",
        "Fee_Commission": "Fee & Commission Income (INR Cr)"
    }.keys(), format_func=lambda x: {
        "Annual_Spends": "Annual Spends (INR Cr)",
        "Cards_in_Force": "Cards in Force (Crores)",
        "Receivables": "Receivables (INR Cr)",
        "Yield_Rate": "Yield / Interest Rate (%)",
        "Fee_Commission": "Fee & Commission Income (INR Cr)"
    }[x])

    col1, col2 = st.columns(2)

    with col1:
        st.subheader(f"India — {metric} by Bank")
        fig = px.line(india_f, x="Year", y=metric, color="Bank",
                      color_discrete_map=BANKS_INDIA, markers=True,
                      template="plotly_dark")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader(f"UAE — {metric} by Bank")
        fig2 = px.line(uae_f, x="Year", y=metric, color="Bank",
                       color_discrete_map=BANKS_UAE, markers=True,
                       template="plotly_dark")
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("YoY Growth Rate — Annual Spends")
    yoy_data = []
    for country, cdf in [("India", india_f), ("UAE", uae_f)]:
        for bank in cdf["Bank"].unique():
            bdf = cdf[cdf["Bank"] == bank].sort_values("Year")
            bdf = bdf.copy()
            bdf["YoY_Growth"] = bdf["Annual_Spends"].pct_change() * 100
            bdf["Country"] = country
            yoy_data.append(bdf)
    yoy_df = pd.concat(yoy_data).dropna(subset=["YoY_Growth"])
    fig3 = px.line(yoy_df, x="Year", y="YoY_Growth", color="Bank", facet_col="Country",
                   markers=True, template="plotly_dark",
                   labels={"YoY_Growth": "YoY Growth (%)"},
                   color_discrete_map={**BANKS_INDIA, **BANKS_UAE})
    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Receivables-to-Spends Ratio (Financial Literacy Proxy)")
    for data, label in [(india_f, "India"), (uae_f, "UAE")]:
        data = data.copy()
        data["Recv_Spend_Ratio"] = data["Receivables"] / data["Annual_Spends"]
    ratio_df = df_filtered.copy()
    ratio_df["Recv_Spend_Ratio"] = ratio_df["Receivables"] / ratio_df["Annual_Spends"]
    fig4 = px.line(ratio_df, x="Year", y="Recv_Spend_Ratio", color="Bank",
                   facet_col="Country", markers=True, template="plotly_dark",
                   labels={"Recv_Spend_Ratio": "Receivables / Spends"},
                   color_discrete_map={**BANKS_INDIA, **BANKS_UAE})
    st.plotly_chart(fig4, use_container_width=True)
    st.info("📌 A **declining** ratio in India signals improving financial literacy (less revolving debt relative to spends). The UAE's **persistently higher** ratio reflects expatriate consumption patterns.")


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 4: CORRELATION & REGRESSION
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🔗 Correlation & Regression":
    st.title("🔗 Correlation & Regression Analysis")
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Pearson Correlation — India")
        numeric_cols = ["Annual_Spends", "Cards_in_Force", "Receivables", "Yield_Rate", "Fee_Commission"]
        corr_india = india_df[numeric_cols].corr()
        fig = px.imshow(corr_india, text_auto=".2f", color_continuous_scale="RdBu_r",
                        template="plotly_dark", zmin=-1, zmax=1)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Pearson Correlation — UAE")
        corr_uae = uae_df[numeric_cols].corr()
        fig2 = px.imshow(corr_uae, text_auto=".2f", color_continuous_scale="RdBu_r",
                         template="plotly_dark", zmin=-1, zmax=1)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")
    st.subheader("Reward Salience vs Annual Spends — Scatter + Regression")

    col3, col4 = st.columns(2)
    for col, data, label, color in [
        (col3, india_df, "India", INDIA_COLOR),
        (col4, uae_df, "UAE", UAE_COLOR)
    ]:
        r, p = stats.pearsonr(data["Fee_Commission"], data["Annual_Spends"])
        slope, intercept, *_ = stats.linregress(data["Fee_Commission"], data["Annual_Spends"])
        x_line = np.linspace(data["Fee_Commission"].min(), data["Fee_Commission"].max(), 100)
        y_line = slope * x_line + intercept

        fig = px.scatter(data, x="Fee_Commission", y="Annual_Spends", color="Bank",
                         template="plotly_dark", title=f"{label}  |  r = {r:.3f}  (p = {p:.4f})",
                         labels={"Fee_Commission": "Fee & Commission Income (INR Cr)",
                                 "Annual_Spends": "Annual Spends (INR Cr)"})
        fig.add_trace(go.Scatter(x=x_line, y=y_line, mode="lines",
                                 line=dict(color="white", dash="dash"), name="Regression Line"))
        col.plotly_chart(fig, use_container_width=True)

    st.subheader("Interest Rate Sensitivity — Scatter + Regression")
    col5, col6 = st.columns(2)
    for col, data, label in [(col5, india_df, "India"), (col6, uae_df, "UAE")]:
        r, p = stats.pearsonr(data["Yield_Rate"], data["Annual_Spends"])
        slope, intercept, *_ = stats.linregress(data["Yield_Rate"], data["Annual_Spends"])
        x_line = np.linspace(data["Yield_Rate"].min(), data["Yield_Rate"].max(), 100)
        y_line = slope * x_line + intercept

        fig = px.scatter(data, x="Yield_Rate", y="Annual_Spends", color="Bank",
                         template="plotly_dark", title=f"{label}  |  r = {r:.3f}  (p = {p:.4f})",
                         labels={"Yield_Rate": "Yield / Interest Rate (%)",
                                 "Annual_Spends": "Annual Spends (INR Cr)"})
        fig.add_trace(go.Scatter(x=x_line, y=y_line, mode="lines",
                                 line=dict(color="yellow", dash="dash"), name="Regression Line"))
        col.plotly_chart(fig, use_container_width=True)

    st.info("""
    **Key Findings:**
    - **Reward salience** (Fee & Commission Income) is a near-perfect predictor of consumer spending:
      India r = 0.964 | UAE r = 1.000
    - **Interest rate sensitivity** is statistically *insignificant* in India (r = −0.216, p = 0.131)
    - UAE shows a positive interest rate–spend correlation (r = +0.536), reflecting premium product-mix effects
    """)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 5: BANK-WISE DEEP DIVE
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🏦 Bank-wise Deep Dive":
    st.title("🏦 Bank-wise Deep Dive")
    st.markdown("---")

    country = st.radio("Country", ["India", "UAE"], horizontal=True)
    banks = list(BANKS_INDIA.keys()) if country == "India" else list(BANKS_UAE.keys())
    selected_bank = st.selectbox("Select Bank", banks)

    bdf = df[df["Bank"] == selected_bank].sort_values("Year")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Avg Annual Spends (Cr)", f"{bdf['Annual_Spends'].mean():,.0f}")
    col2.metric("Avg Interest Rate", f"{bdf['Yield_Rate'].mean():.1f}%")
    col3.metric("Avg Receivables (Cr)", f"{bdf['Receivables'].mean():,.0f}")
    col4.metric("Avg Fee Income (Cr)", f"{bdf['Fee_Commission'].mean():,.0f}")

    st.markdown("---")

    fig = make_subplots(rows=2, cols=2,
                        subplot_titles=["Annual Spends", "Cards in Force",
                                        "Receivables", "Fee & Commission Income"])
    metrics = [("Annual_Spends", 1, 1), ("Cards_in_Force", 1, 2),
               ("Receivables", 2, 1), ("Fee_Commission", 2, 2)]
    color = BANKS_INDIA.get(selected_bank, BANKS_UAE.get(selected_bank, "#00b4d8"))

    for metric, row, col in metrics:
        fig.add_trace(go.Scatter(x=bdf["Year"], y=bdf[metric], mode="lines+markers",
                                 name=metric, line=dict(color=color, width=2),
                                 marker=dict(size=8)), row=row, col=col)
    fig.update_layout(template="plotly_dark", height=500, showlegend=False,
                      title_text=f"{selected_bank} — All Metrics (2016–2025)")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Raw Data")
    st.dataframe(bdf.set_index("Year"), use_container_width=True)

    st.subheader("Receivables-to-Spends Ratio Over Time")
    bdf = bdf.copy()
    bdf["Ratio"] = bdf["Receivables"] / bdf["Annual_Spends"]
    fig2 = px.area(bdf, x="Year", y="Ratio", template="plotly_dark",
                   title="Receivables / Annual Spends (lower = more financially responsible)",
                   labels={"Ratio": "Ratio"}, color_discrete_sequence=[color])
    st.plotly_chart(fig2, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 6: INDIA vs UAE COMPARISON
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🌍 India vs UAE Comparison":
    st.title("🌍 India vs UAE — Head-to-Head")
    st.markdown("---")

    yearly_india = india_f.groupby("Year").agg(
        Annual_Spends=("Annual_Spends", "sum"),
        Receivables=("Receivables", "sum"),
        Fee_Commission=("Fee_Commission", "sum"),
        Yield_Rate=("Yield_Rate", "mean"),
        Cards_in_Force=("Cards_in_Force", "sum")
    ).reset_index()
    yearly_india["Country"] = "India"

    yearly_uae = uae_f.groupby("Year").agg(
        Annual_Spends=("Annual_Spends", "sum"),
        Receivables=("Receivables", "sum"),
        Fee_Commission=("Fee_Commission", "sum"),
        Yield_Rate=("Yield_Rate", "mean"),
        Cards_in_Force=("Cards_in_Force", "sum")
    ).reset_index()
    yearly_uae["Country"] = "UAE"

    combined = pd.concat([yearly_india, yearly_uae])

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Annual Spends Trajectory")
        fig = px.line(combined, x="Year", y="Annual_Spends", color="Country",
                      markers=True, template="plotly_dark",
                      color_discrete_map={"India": INDIA_COLOR, "UAE": UAE_COLOR},
                      labels={"Annual_Spends": "Total Annual Spends (INR Cr)"})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Average Interest Rate Trend")
        fig2 = px.line(combined, x="Year", y="Yield_Rate", color="Country",
                       markers=True, template="plotly_dark",
                       color_discrete_map={"India": INDIA_COLOR, "UAE": UAE_COLOR},
                       labels={"Yield_Rate": "Avg Yield / Interest Rate (%)"})
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Fee & Commission Income (Reward Salience Proxy)")
        fig3 = px.area(combined, x="Year", y="Fee_Commission", color="Country",
                       template="plotly_dark",
                       color_discrete_map={"India": INDIA_COLOR, "UAE": UAE_COLOR},
                       labels={"Fee_Commission": "Fee & Commission Income (INR Cr)"})
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.subheader("Receivables Growth")
        fig4 = px.bar(combined, x="Year", y="Receivables", color="Country",
                      barmode="group", template="plotly_dark",
                      color_discrete_map={"India": INDIA_COLOR, "UAE": UAE_COLOR},
                      labels={"Receivables": "Total Receivables (INR Cr)"})
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown("---")
    st.subheader("📋 Summary Comparison Table")
    summary = pd.DataFrame({
        "Metric": ["Avg Annual Spends (Cr)", "Avg Interest Rate (%)", "Avg Receivables (Cr)",
                   "Avg Fee Income (Cr)", "Reward-Spend Correlation (r)", "Rate-Spend Correlation (r)"],
        "India": [f"{india_df['Annual_Spends'].mean():,.0f}", f"{india_df['Yield_Rate'].mean():.1f}%",
                  f"{india_df['Receivables'].mean():,.0f}", f"{india_df['Fee_Commission'].mean():,.0f}",
                  "0.964 ✅", "−0.216 (p=0.131, ns) ❌"],
        "UAE": [f"{uae_df['Annual_Spends'].mean():,.0f}", f"{uae_df['Yield_Rate'].mean():.1f}%",
                f"{uae_df['Receivables'].mean():,.0f}", f"{uae_df['Fee_Commission'].mean():,.0f}",
                "1.000 ✅", "+0.536 ⚠️"]
    })
    st.dataframe(summary.set_index("Metric"), use_container_width=True)

    st.info("""
    **Regulatory Insights:**
    - 🇮🇳 **India (RBI):** Interventionist framework with capped rates — reward competition is the primary differentiator
    - 🇦🇪 **UAE (CBUAE):** Market-led regime — higher freedom for banks to design incentive-heavy products
    - India's declining receivables-to-spends ratio → improving financial literacy
    - UAE's persistently higher revolving balances → expatriate consumption-driven behaviour
    """)

# ─── Footer ──────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption("IBR Final Report | Sidharth Varma | MS25GF020 | SP Jain School of Global Management | MGB October 2025")
