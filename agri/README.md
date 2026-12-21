# Agricultural Market Intelligence & Farmer Decision Support System

## Project Overview
An interactive data analytics project examining tomato market prices and reported quantities across 14 markets in Coimbatore district, Tamil Nadu, India.

## Dashboard Features
- Date and market filters
- Key performance indicators
- Daily price trend
- Reported quantity trend
- Market-wise price comparison
- Market performance and stability ranking
- Price volatility analysis
- Monthly analysis and data coverage
- Filtered CSV downloads

## Dataset
The project uses Agmarknet market data retrieved through the CEDA API.
The analysis covers 5 August 2024 to 30 October 2025. The matched analytical dataset contains 5,079 records across 14 markets.

## Methodology
- Data preparation and cleaning
- Price and quantity data integration
- Exploratory data analysis
- Monthly trend analysis
- Market-level comparison
- Coefficient of Variation (CV) for price variability
- Percentile-based indicative market ranking

## Limitations
- Reporting coverage varies by month.
- API quantity units and price units should be verified against source documentation before operational use.
- Rankings are analytical indicators, not guaranteed profit or selling recommendations.
- Transportation costs, road distances, and farmer-specific costs are not included.

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deployment
This project can be deployed using Streamlit Community Cloud by connecting the GitHub repository and selecting `app.py`.
