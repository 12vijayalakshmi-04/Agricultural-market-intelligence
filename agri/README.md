
# 🌱 Agricultural Market Intelligence & Farmer Decision Support System

An interactive data analytics dashboard for exploring tomato market prices and reported quantities across 14 markets in Coimbatore district, Tamil Nadu, India.

## 🚀 Live Dashboard
https://agri-market-intelligence.streamlit.app/

## 📊 Dashboard Features

### 1. Overview
- Average, median and highest price KPIs
- Price movement over time
- Market price leaderboard
- Monthly market pulse

### 2. Price Trends
- Daily, weekly and monthly price analysis
- Moving average visualization
- Compare two date periods
- Box plot, violin plot and histogram

### 3. Market Comparison
- Compare multiple markets
- Average and median price comparison
- Price standard deviation
- Reported quantity comparison
- Price versus quantity relationship

### 4. Risk & Stability
- Coefficient of Variation (CV) analysis
- Market price variability ranking
- Historical risk-return visualization
- Monthly price heatmap
- Downloadable risk analysis

### 5. Data Explorer
- Search markets
- Select columns
- View filtered records
- Download filtered CSV data
- Data quality snapshot

## 📁 Project Structure

```text
agricultural-market-intelligence/
│
├── agri/
│   ├── app.py
│   ├── assets/
│   │   └── tomato_farm.png
│   └── data/
│       └── cleaned_tomato_data.csv
│
├── 01_monthly_price.png
├── 02_monthly_quantity.png
├── 03_market_volatility.png
├── 04_risk_adjusted_ranking.png
├── project_findings.txt
├── README.md
└── requirements.txt
```

## 📂 Dataset

- **Source:** Agmarknet market data through the CEDA API
- **Commodity:** Tomato
- **Location:** Coimbatore district, Tamil Nadu
- **Period:** 5 August 2024 – 30 October 2025
- **Records:** 5,079 matched analytical records
- **Markets:** 14

## 🛠️ Technologies Used

- Python
- Pandas
- NumPy
- Plotly
- Streamlit

## 🔍 Methodology

1. Data collection through the CEDA API
2. Data cleaning and preprocessing
3. Price and quantity data integration
4. Exploratory Data Analysis
5. Monthly and market-wise analysis
6. Price variability measurement using Coefficient of Variation
7. Interactive visualization and market comparison

## 💻 Run Locally

From the repository root:

```bash
pip install -r requirements.txt
streamlit run agri/app.py
```

## ☁️ Deployment

The application is deployed using Streamlit Community Cloud and connected to GitHub.

## ⚠️ Limitations

- Reporting coverage varies by market and month.
- Price and quantity units must be verified against source documentation.
- Historical rankings are analytical indicators, not guaranteed selling or profit recommendations.
- Transportation expenses, distance, storage costs and farmer-specific expenses are not included.

## 👩‍💻 Project Objective

To transform agricultural market data into interactive insights that support market comparison, historical price analysis and data-driven exploration.

---

**Agricultural Market Intelligence | Tomato Market Analytics | Coimbatore, Tamil Nadu**
 Community Cloud by connecting the GitHub repository and selecting `app.py`.
