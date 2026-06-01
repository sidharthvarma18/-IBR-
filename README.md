# IBR Dashboard — Credit Card Financial Behaviour | India & UAE

**Sidharth Varma | MS25GF020 | SP Jain School of Global Management | MGB October 2025**

---

## Overview

An interactive Streamlit dashboard built on the IBR Final Report:

> *"Influence of Credit Card Rates and Rewards on Consumer Financial Behaviour in the UAE and India"*

The dashboard analyses **100 bank-year observations** (2016–2025) across five leading credit card issuers in India (HDFC, ICICI, SBI Card, Axis, Kotak) and five in UAE (Emirates NBD, FAB, ADCB, Mashreq, Dubai Islamic Bank).

---

## Dashboard Pages

| Page | Description |
|------|-------------|
| 🏠 Overview | KPI metrics, market-level spends breakdown, research hypotheses |
| 📊 Descriptive Statistics | Mean, SD, skewness, kurtosis, box plots, histograms |
| 📈 Trend Analysis | YoY growth, receivables-to-spends ratio, per-bank trends |
| 🔗 Correlation & Regression | Pearson correlation heatmaps, reward salience vs spends scatter plots |
| 🏦 Bank-wise Deep Dive | Drill-down for any individual bank across all metrics |
| 🌍 India vs UAE Comparison | Side-by-side head-to-head across all key variables |

---

## Run Locally

```bash
git clone <your-repo-url>
cd ibr_dashboard
pip install -r requirements.txt
streamlit run app.py
```

---

## Deploy on Streamlit Cloud

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo
4. Set **Main file path** to `app.py`
5. Click **Deploy** ✅

---

## File Structure

```
ibr_dashboard/
├── app.py              # Main Streamlit application
├── data.xlsx           # IBR data (100 bank-year observations)
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## Key Findings

- **Reward salience** (Fee & Commission Income) is a near-perfect predictor of consumer spending — India r = 0.964, UAE r = 1.000
- **Interest rate sensitivity** is statistically insignificant in India (r = −0.216, p = 0.131)
- India's declining receivables-to-spends ratio signals improving financial literacy
- UAE's higher revolving balances reflect expatriate consumption patterns

---

*Mentor: Dr. Noushin Bagheri | SP Jain School of Global Management*
