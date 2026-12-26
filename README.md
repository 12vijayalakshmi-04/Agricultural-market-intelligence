# 🍅 Tomato Market Analysis: Coimbatore & Tiruppur

**Live app:** https://agri-market-intelligence.streamlit.app/

## Problem
Which market has given tomato farmers a better price?

## Data
CEDA Agmarknet API, 5 August 2024 to 30 October 2025, 5,079 records, 14 markets.

## Features
- Tamil and English
- Farmer tab: compare top markets after transport cost
- Price trends, market comparison, price stability
- Data download

## Findings
- Highest average modal price: Mettupalayam Uzhavar Sandhai (₹2695 per quintal)
- Lowest price variation: Sulur Uzhavar Sandhai (CV 40%)
- Highest monthly average: October 2024

## Tools
Python, Pandas, NumPy, Plotly, Streamlit

## Run
    pip install -r agri/requirements.txt
    streamlit run agri/app.py

## Limitations
- Past data only, not live prices or a forecast
- Markets report on different days, so simple averages are not fully fair
- Transport, commission and wastage data are not included
- Price units should be confirmed with the source
