"""Fetch new CEDA tomato records and add them to data/cleaned_tomato_data.csv."""
import os
import sys
from pathlib import Path

import pandas as pd
import requests

CSV = Path(__file__).parent / "data" / "cleaned_tomato_data.csv"
API = "https://api.ceda.ashoka.edu.in/v1/agmarknet/"
MARKETS = [1102, 10146, 10147, 10148, 10149, 10150, 10151, 10152,
           10153, 10321, 10323, 10324, 10325, 10326]
KEYS = ["date", "market_id"]


def fetch(endpoint, token, start, end):
    payload = {"commodity_id": 78, "state_id": 33, "district_id": [632], "market_id": MARKETS,
               "from_date": f"{start:%Y-%m-%d}", "to_date": f"{end:%Y-%m-%d}"}
    r = requests.post(API + endpoint, json=payload, timeout=60,
                      headers={"Authorization": f"Bearer {token}"})
    r.raise_for_status()
    d = pd.DataFrame(r.json().get("output", {}).get("data", []))
    if not d.empty:
        d["date"] = pd.to_datetime(d["date"]).dt.strftime("%Y-%m-%d")
        d["market_id"] = d["market_id"].astype(int)
    return d


def main():
    token = os.environ.get("CEDA_API_KEY")
    if not token:
        sys.exit("CEDA_API_KEY is not set")
    old = pd.read_csv(CSV)
    old["date"] = pd.to_datetime(old["date"]).dt.strftime("%Y-%m-%d")
    # Re-read the last 30 days too, because reports can arrive late.
    start = pd.to_datetime(old["date"].max()) - pd.Timedelta(days=30)
    today = pd.Timestamp.today().normalize()

    parts = []
    while start <= today:  # one month per request keeps responses small
        end = min(start + pd.Timedelta(days=29), today)
        prices = fetch("prices", token, start, end)
        if not prices.empty:
            qty = fetch("quantities", token, start, end)
            if not qty.empty:
                col = next((c for c in qty.columns if "quantity" in c or "arrival" in c), None)
                if col is None:
                    sys.exit(f"Unknown quantity columns: {list(qty.columns)}")
                qty = qty.groupby(KEYS, as_index=False)[col].sum().rename(columns={col: "quantity"})
                prices = prices.merge(qty, on=KEYS, how="left")
            parts.append(prices)
        print(f"{start:%d-%m-%Y} to {end:%d-%m-%Y}: {len(prices)} rows")
        start = end + pd.Timedelta(days=1)

    if not parts:
        print("No records returned. CSV not changed.")
        return
    new = pd.concat(parts, ignore_index=True).drop_duplicates(KEYS, keep="last")
    if "market_name" in old.columns:
        names = old.drop_duplicates("market_id").set_index("market_id")["market_name"]
        new["market_name"] = new["market_id"].map(names)
    new = new[[c for c in new.columns if c in old.columns]]
    merged = pd.concat([old, new], ignore_index=True).drop_duplicates(KEYS, keep="last")
    merged.sort_values(KEYS).to_csv(CSV, index=False)
    print(f"Rows: {len(old)} -> {len(merged)}. Latest date: {merged['date'].max()}")


if __name__ == "__main__":
    main()
