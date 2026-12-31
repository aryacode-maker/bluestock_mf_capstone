# Bluestock Mutual Fund Analytics Capstone

## Project overview
An end-to-end mutual-fund analytics project covering data ingestion, cleaning, exploratory analysis, fund performance/risk metrics, advanced portfolio analytics, and a four-page Power BI dashboard design.

> **Data note:** Findings below are calculated from the CSV files supplied in this project archive. Treat the dataset as project/educational data; validate against official AMFI/AMC sources before using it for real investment decisions.

## Repository structure
```text
bluestock_mf_capstone/
├── data/
│   ├── raw/                 # Original source CSV files
│   ├── processed/           # Cleaned and analysis-ready datasets
│   └── db/                  # SQLite database
├── notebooks/               # Ingestion, cleaning, EDA, performance, advanced analytics
├── scripts/                 # ETL, NAV fetch, metrics and SQL runner
├── sql/                     # Database schema and SQL queries
├── reports/                 # Exported CSV analyses and charts
├── dashboard/               # Power BI .pbix file (create in Power BI Desktop)
├── README.md
└── requirements.txt
```

## Data assets
Processed datasets include fund master, NAV history, scheme performance, fund-house AUM, SIP inflows, category inflows, folio counts, investor transactions, portfolio holdings, benchmark indices and data-quality report.

## Key results from the supplied dataset
- 40 schemes are present in the scheme-performance table; mean 1Y, 3Y and 5Y returns are **14.38%**, **14.09%** and **14.52%**.
- Monthly SIP inflow increased from **₹11,517 crore** (2022-01) to **₹31,002 crore** (2025-12).
- Active SIP accounts rose from **4.91 crore** to **9.35 crore**.
- Total folios rose from **13.26 crore** to **26.12 crore** over the period represented.
- Investor transaction sample: **32,778 rows**; SIP 60.2%, Lumpsum 24.7%, Redemption 15.2%.

## Run the project
1. Create and activate a virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. Run the ETL script: `python scripts/etl_pipeline.py`
4. Run SQL setup/queries: `python scripts/run_sql.py`
5. Open notebooks in order: `01_data_ingestion.ipynb` through `05_advanced_analytics.ipynb`.

Commands may vary depending on your local folder and Python installation.

## Power BI dashboard
Create a four-page report using the page blueprint and DAX measures in `PowerBI_Dashboard_Guide.md` and `PowerBI_Measures.dax`:
1. Industry Overview
2. Fund Performance
3. Investor Analytics
4. SIP & Market Trends

Import the processed CSVs from `data/processed/`. Create relationships on `amfi_code` and date/month keys where appropriate. Save the finished Power BI Desktop file as `dashboard/Bluestock_Mutual_Fund_Dashboard.pbix`.

## Deliverables
- Final report: `Final_Report.pdf`
- Presentation: `Presentation_12_Slides.pptx`
- Dashboard instructions and measures: `PowerBI_Dashboard_Guide.md`, `PowerBI_Measures.dax`

## Limitations
A `.pbix` is a native Power BI Desktop artifact and must be saved from Power BI Desktop. The supplied project archive does not contain a finished `.pbix`; the guide and DAX file provide the page layout, visuals, relationships and measures to build it.
