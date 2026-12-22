# Agricultural Market Intelligence — Advanced Streamlit App

## Folder structure

```text
agricultural-market-intelligence/
├── agri/
│   ├── app.py
│   ├── assets/
│   │   └── tomato_farm.png
│   └── data/
│       └── cleaned_tomato_data.csv
└── requirements.txt
```

Copy your existing `cleaned_tomato_data.csv` into `agri/data/`.
The app reads the CSV and tomato image from these relative folders.
It does not create directories at runtime, so it avoids the Streamlit Cloud
`PermissionError` caused by `Path.mkdir()`.

## Streamlit Cloud

Set the Main file path to `agri/app.py`.

## Features

- Sidebar filters for date range, markets, and price metric
- Colour-accented KPI cards
- Tomato farm hero image
- Daily/weekly/monthly trend exploration and moving average
- Custom two-period date comparison
- Multi-market trend and metric comparisons
- Price/quantity scatter analysis when quantity exists
- CV-based historical risk and stability analysis
- Monthly market heatmap
- Data explorer, data quality snapshot, and CSV downloads

All insights are descriptive. Verify source units before operational decisions.
