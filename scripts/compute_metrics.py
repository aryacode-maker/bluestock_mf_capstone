from pathlib import Path
import pandas as pd
import numpy as np

# =====================================
# 1. PROJECT PATH
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

NAV_FILE = PROCESSED_DIR / "nav_history.csv"

# Risk-free rate: 6.5%
RISK_FREE_RATE = 0.065

TRADING_DAYS = 252


# =====================================
# 2. MAIN FUNCTION
# =====================================

def calculate_metrics():

    print("\n===================================")
    print("BLUESTOCK PERFORMANCE ANALYTICS")
    print("===================================")

    if not NAV_FILE.exists():
        raise FileNotFoundError(
            "nav_history.csv not found. Run etl_pipeline.py first."
        )

    df = pd.read_csv(NAV_FILE)

    # Identify columns
    nav_column = next(
        (c for c in ["nav", "net_asset_value", "nav_value"]
         if c in df.columns),
        None
    )

    date_column = next(
        (c for c in ["date", "nav_date", "valuation_date"]
         if c in df.columns),
        None
    )

    scheme_column = next(
        (c for c in [
            "amfi_code",
            "scheme_code",
            "fund_code",
            "scheme_id"
        ] if c in df.columns),
        None
    )

    if nav_column is None:
        raise ValueError(
            f"NAV column not found. Available columns: {list(df.columns)}"
        )

    if date_column is None:
        raise ValueError(
            f"Date column not found. Available columns: {list(df.columns)}"
        )

    # Convert data types
    df[date_column] = pd.to_datetime(
        df[date_column],
        errors="coerce"
    )

    df[nav_column] = pd.to_numeric(
        df[nav_column],
        errors="coerce"
    )

    # Remove invalid rows
    df = df.dropna(subset=[date_column, nav_column])
    df = df[df[nav_column] > 0]

    if scheme_column is None:
        df["scheme_code"] = "ALL_FUNDS"
        scheme_column = "scheme_code"

    df = df.sort_values([scheme_column, date_column])

    results = []
    all_returns = []

    # =====================================
    # 3. CALCULATE FUND-WISE METRICS
    # =====================================

    for scheme, group in df.groupby(scheme_column):

        group = group.sort_values(date_column).copy()

        group["daily_return"] = group[nav_column].pct_change()

        returns = group["daily_return"].dropna()

        if len(returns) < 2:
            print(f"Skipping {scheme}: insufficient NAV history")
            continue

        first_nav = group[nav_column].iloc[0]
        last_nav = group[nav_column].iloc[-1]

        days = (
            group[date_column].iloc[-1]
            - group[date_column].iloc[0]
        ).days

        # CAGR
        if days > 0 and first_nav > 0:
            cagr = (
                (last_nav / first_nav) ** (365.25 / days) - 1
            ) * 100
        else:
            cagr = np.nan

        # Annualised volatility
        volatility = returns.std() * np.sqrt(TRADING_DAYS) * 100

        # Annualised Sharpe Ratio
        daily_risk_free = (
            (1 + RISK_FREE_RATE) ** (1 / TRADING_DAYS) - 1
        )

        excess_returns = returns - daily_risk_free

        if returns.std() != 0:
            sharpe = (
                excess_returns.mean()
                / returns.std()
            ) * np.sqrt(TRADING_DAYS)
        else:
            sharpe = np.nan

        # Maximum drawdown
        cumulative_max = group[nav_column].cummax()

        drawdown = (
            group[nav_column] / cumulative_max
        ) - 1

        max_drawdown = drawdown.min() * 100

        results.append({
            "scheme_code": scheme,
            "first_nav": first_nav,
            "last_nav": last_nav,
            "CAGR_percent": cagr,
            "annualized_volatility_percent": volatility,
            "sharpe_ratio": sharpe,
            "maximum_drawdown_percent": max_drawdown,
            "observations": len(group)
        })

        temp = group[
            [date_column, scheme_column, "daily_return"]
        ].copy()

        temp = temp.rename(columns={
            date_column: "date",
            scheme_column: "scheme_code"
        })

        all_returns.append(temp)

        print(f"\nScheme: {scheme}")
        print(f"CAGR: {cagr:.2f}%")
        print(f"Volatility: {volatility:.2f}%")
        print(f"Sharpe Ratio: {sharpe:.2f}")
        print(f"Maximum Drawdown: {max_drawdown:.2f}%")

    # =====================================
    # 4. SAVE RESULTS
    # =====================================

    if not results:
        raise ValueError(
            "No performance metrics calculated. Check the NAV data."
        )

    metrics_df = pd.DataFrame(results)

    metrics_path = REPORT_DIR / "performance_metrics.csv"

    metrics_df.to_csv(metrics_path, index=False)

    if all_returns:
        returns_df = pd.concat(all_returns, ignore_index=True)

        returns_path = REPORT_DIR / "daily_returns.csv"

        returns_df.to_csv(returns_path, index=False)

    print("\n===================================")
    print("PERFORMANCE ANALYSIS COMPLETED")
    print("===================================")

    print("Metrics saved:", metrics_path)
    print("Daily returns saved:", returns_path)


# =====================================
# 5. RUN SCRIPT
# =====================================

if __name__ == "__main__":
    calculate_metrics()