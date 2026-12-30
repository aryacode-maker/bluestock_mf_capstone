
from pathlib import Path
import requests
import pandas as pd
import sqlite3
import time
from datetime import datetime

# =====================================
# 1. PROJECT PATH
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_DIR = BASE_DIR / "data" / "db"
REPORT_DIR = BASE_DIR / "reports"

for folder in [RAW_DIR, PROCESSED_DIR, DB_DIR, REPORT_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

# =====================================
# 2. MUTUAL FUND SCHEME CODES
# =====================================

SCHEME_CODES = [
    125497,  # HDFC Top 100
    119551,  # SBI Bluechip
    120503,  # ICICI Bluechip
    118632,  # Nippon Large Cap
    119092,  # Axis Bluechip
    120841   # Kotak Bluechip
]

BASE_URL = "https://api.mfapi.in/mf"

# =====================================
# 3. FETCH NAV DATA
# =====================================

def fetch_nav(scheme_code):

    url = f"{BASE_URL}/{scheme_code}"

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        result = response.json()

        if not result.get("data"):
            print(f"No NAV data for {scheme_code}")
            return None

        scheme_name = result["meta"]["scheme_name"]
        fund_house = result["meta"].get("fund_house", "")

        records = []

        for item in result["data"]:

            records.append({
                "scheme_code": scheme_code,
                "scheme_name": scheme_name,
                "fund_house": fund_house,
                "date": item["date"],
                "nav": float(item["nav"])
            })

        df = pd.DataFrame(records)

        df["date"] = pd.to_datetime(
            df["date"],
            format="%d-%m-%Y",
            errors="coerce"
        )

        df = df.dropna(subset=["date", "nav"])
        df = df.drop_duplicates(
            subset=["scheme_code", "date"]
        )

        print(f"SUCCESS: {scheme_name}")
        print(f"Records: {len(df)}")

        return df

    except (
        requests.exceptions.RequestException,
        ValueError,
        KeyError,
        TypeError
    ) as error:

        print(f"FAILED: {scheme_code} - {error}")
        return None


# =====================================
# 4. MAIN FUNCTION
# =====================================

def main():

    print("\n================================")
    print("BLUESTOCK LIVE NAV FETCHER")
    print("================================")

    all_data = []

    for code in SCHEME_CODES:

        print(f"\nFetching scheme: {code}")

        df = fetch_nav(code)

        if df is not None and not df.empty:
            all_data.append(df)

        time.sleep(1)

    if not all_data:
        print("No NAV data fetched.")
        return

    final_df = pd.concat(all_data, ignore_index=True)

    final_df = final_df.sort_values(
        ["scheme_code", "date"]
    )

    # =================================
    # 5. SAVE CSV
    # =================================

    csv_path = PROCESSED_DIR / "live_nav_history.csv"

    final_df.to_csv(csv_path, index=False)

    # =================================
    # 6. SAVE LATEST NAV
    # =================================

    latest_df = (
        final_df.sort_values("date")
        .groupby("scheme_code")
        .tail(1)
        .copy()
    )

    latest_path = REPORT_DIR / "latest_nav.csv"

    latest_df.to_csv(latest_path, index=False)

    # =================================
    # 7. UPDATE SQLITE DATABASE
    # =================================

    db_path = DB_DIR / "bluestock_mf.db"

    with sqlite3.connect(db_path) as connection:

        final_df.to_sql(
            "live_nav_history",
            connection,
            if_exists="replace",
            index=False
        )

        latest_df.to_sql(
            "latest_nav",
            connection,
            if_exists="replace",
            index=False
        )

    # =================================
    # 8. FINAL SUMMARY
    # =================================

    print("\n================================")
    print("NAV FETCH COMPLETED")
    print("================================")

    print("Total schemes:", final_df["scheme_code"].nunique())
    print("Total NAV records:", len(final_df))

    print("Saved:", csv_path)
    print("Saved:", latest_path)
    print("Database:", db_path)


if __name__ == "__main__":
    main()
