import pandas as pd
from pathlib import Path

# Project folder location
BASE_DIR = Path(__file__).resolve().parent.parent

# CSV folder location
DATA_DIR = BASE_DIR / "data" / "raw"

# Find all CSV files
csv_files = list(DATA_DIR.glob("*.csv"))

print("Total CSV Files Found:", len(csv_files))

# Load and explore each CSV
for file in csv_files:

    print("\n" + "=" * 60)
    print("FILE NAME:", file.name)
    print("=" * 60)

    df = pd.read_csv(file)

    # Print shape
    print("\nDataset Shape:")
    print(df.shape)

    # Print data types
    print("\nDataset Data Types:")
    print(df.dtypes)

    # Print first 5 rows
    print("\nFirst 5 Rows:")
    print(df.head())

    # Check missing values
    print("\nMissing Values:")
    print(df.isnull().sum())

    # Check duplicates
    print("\nDuplicate Rows:", df.duplicated().sum())


# Store loaded datasets
datasets = {}

# Load and explore all CSV files
for file in csv_files:

    print("\n" + "=" * 60)
    print("FILE NAME:", file.name)
    print("=" * 60)

    df = pd.read_csv(file)

    datasets[file.stem] = df

    print("\nDataset Shape:")
    print(df.shape)

    print("\nDataset Data Types:")
    print(df.dtypes)

    print("\nFirst 5 Rows:")
    print(df.head())

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nDuplicate Rows:", df.duplicated().sum())


# ==========================================
# FUND MASTER ANALYSIS
# ==========================================

if "fund_master" in datasets:

    df = datasets["fund_master"]

    print("\n" + "=" * 60)
    print("FUND MASTER ANALYSIS")
    print("=" * 60)

    # Show column names
    print("\nAvailable Columns:")
    print(df.columns.tolist())

    # Unique Fund Houses
    print("\n1. Unique Fund Houses:")
    if "fund_house" in df.columns:
        print(df["fund_house"].unique())
        print("Total Fund Houses:", df["fund_house"].nunique())

    # Fund Categories
    print("\n2. Fund Categories:")
    if "category" in df.columns:
        print(df["category"].unique())

    # Sub Categories
    print("\n3. Sub Categories:")
    if "sub_category" in df.columns:
        print(df["sub_category"].unique())

    # Risk Grades
    print("\n4. Risk Grades:")
    if "risk_grade" in df.columns:
        print(df["risk_grade"].unique())

    # AMFI Scheme Codes
    print("\n5. AMFI Scheme Codes:")
    if "scheme_code" in df.columns:
        print(df["scheme_code"].head(10))
        print("Total Unique Scheme Codes:",
              df["scheme_code"].nunique())
        print("Duplicate Scheme Codes:",
              df["scheme_code"].duplicated().sum())
        print("Missing Scheme Codes:",
              df["scheme_code"].isnull().sum())

else:
    print("\nfund_master.csv not found!")
    print("Please check the CSV file name.")


print("\nDATA INGESTION COMPLETED!")
