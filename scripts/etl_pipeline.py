from pathlib import Path
import pandas as pd
import sqlite3
import re
import logging

# =====================================
# 1. PROJECT PATH
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_DIR = BASE_DIR / "data" / "db"
REPORT_DIR = BASE_DIR / "reports"

DB_PATH = DB_DIR / "bluestock_mf.db"

# Create folders if they do not exist
for folder in [PROCESSED_DIR, DB_DIR, REPORT_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

# =====================================
# 2. LOGGING
# =====================================

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

# =====================================
# 3. CLEAN COLUMN NAMES
# =====================================

def clean_column_name(column):
    column = str(column).strip().lower()
    column = re.sub(r"[^a-z0-9]+", "_", column)
    return column.strip("_")


# =====================================
# 4. READ CSV FILE
# =====================================

def read_csv_safely(file_path):

    encodings = ["utf-8", "utf-8-sig", "latin1"]

    for encoding in encodings:
        try:
            return pd.read_csv(file_path, encoding=encoding)
        except UnicodeDecodeError:
            continue

    raise ValueError(f"Could not read CSV: {file_path.name}")


# =====================================
# 5. GET DATASET NAME
# =====================================

def get_table_name(file_name):

    stem = Path(file_name).stem

    # Example:
    # 1788499980509-304c1255-08_investor_transactions
    match = re.search(r"(\d{2})_([a-zA-Z0-9_]+)$", stem)

    if match:
        return match.group(2).lower()

    return clean_column_name(stem)


# =====================================
# 6. MAIN ETL PIPELINE
# =====================================

def run_etl():

    csv_files = sorted(RAW_DIR.glob("*.csv"))

    print("\n===================================")
    print("BLUESTOCK MUTUAL FUND ETL PIPELINE")
    print("===================================")

    print("CSV files found:", len(csv_files))

    if not csv_files:
        raise FileNotFoundError(
            f"No CSV files found inside: {RAW_DIR}"
        )

    connection = sqlite3.connect(DB_PATH)

    quality_report = []
    successful = 0
    failed = 0

    try:

        for file_path in csv_files:

            print(f"\nProcessing: {file_path.name}")

            try:

                # Read CSV
                df = read_csv_safely(file_path)

                original_rows = len(df)

                # Clean column names
                df.columns = [
                    clean_column_name(col)
                    for col in df.columns
                ]

                # Remove completely empty rows
                df = df.dropna(how="all")

                # Remove duplicate rows
                duplicate_count = int(df.duplicated().sum())
                df = df.drop_duplicates()

                # Remove spaces from text values
                for col in df.select_dtypes(include=["object"]).columns:
                    df[col] = df[col].map(
                        lambda value: value.strip()
                        if isinstance(value, str)
                        else value
                    )

                # Dataset/table name
                table_name = get_table_name(file_path.name)

                # Save cleaned CSV
                output_file = PROCESSED_DIR / f"{table_name}.csv"
                df.to_csv(output_file, index=False)

                # Save into SQLite
                df.to_sql(
                    table_name,
                    connection,
                    if_exists="replace",
                    index=False
                )

                # Missing values
                missing_values = int(df.isna().sum().sum())

                quality_report.append({
                    "file_name": file_path.name,
                    "table_name": table_name,
                    "original_rows": original_rows,
                    "cleaned_rows": len(df),
                    "duplicate_rows_removed": duplicate_count,
                    "missing_values": missing_values,
                    "columns": len(df.columns),
                    "status": "SUCCESS"
                })

                successful += 1

                print("Table:", table_name)
                print("Rows:", len(df))
                print("Columns:", len(df.columns))
                print("Duplicates removed:", duplicate_count)
                print("Status: SUCCESS")

            except Exception as error:

                failed += 1

                quality_report.append({
                    "file_name": file_path.name,
                    "table_name": get_table_name(file_path.name),
                    "original_rows": 0,
                    "cleaned_rows": 0,
                    "duplicate_rows_removed": 0,
                    "missing_values": 0,
                    "columns": 0,
                    "status": f"FAILED: {error}"
                })

                logging.exception("Failed to process %s", file_path.name)

    finally:
        connection.close()

    # =====================================
    # 7. SAVE DATA QUALITY REPORT
    # =====================================

    report_df = pd.DataFrame(quality_report)

    report_path = REPORT_DIR / "data_quality_summary.csv"

    report_df.to_csv(report_path, index=False)

    # =====================================
    # 8. FINAL SUMMARY
    # =====================================

    print("\n===================================")
    print("ETL PIPELINE COMPLETED")
    print("===================================")

    print("Total files:", len(csv_files))
    print("Successful:", successful)
    print("Failed:", failed)

    print("\nCleaned CSV folder:", PROCESSED_DIR)
    print("Database:", DB_PATH)
    print("Quality report:", report_path)


# =====================================
# 9. RUN SCRIPT
# =====================================

if __name__ == "__main__":
    run_etl()
    