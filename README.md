# Healthcare Analytics Dashboard

A Python + SQL analytics project that processes healthcare claims data to surface KPIs used in operational and executive reporting — mirrors work done at CVS Health.

## Overview

This project analyzes synthetic healthcare claims data (50,000 records) to produce KPI reports across:

- Monthly claims volume and financials
- Claim approval rates by plan type
- Top diagnoses by cost
- Readmission rates by diagnosis
- Member utilization by state
- Provider performance benchmarking

The SQL queries are written for **Snowflake / PostgreSQL / SQL Server** and the Python scripts replicate the same logic for local execution and testing.

## Project Structure

```
healthcare-analytics-dashboard/
├── data/                    # Generated sample data (gitignored in production)
├── output/                  # KPI report CSVs
├── sql/
│   └── healthcare_kpis.sql  # Core KPI queries
├── generate_data.py         # Synthetic data generator
├── analysis.py              # Python KPI analysis
├── requirements.txt
└── README.md
```

## Setup & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate sample data
mkdir data
python generate_data.py

# 3. Run KPI analysis
python analysis.py
```

Output CSVs will be saved to the `/output` folder.

## Key KPIs Produced

| KPI | Description |
|-----|-------------|
| Approval Rate | % of claims approved by plan type |
| Cost per Claim | Average paid amount per approved claim |
| Readmission Rate | % of claims with readmission flag by diagnosis |
| Claims per Member | Utilization ratio by state |
| MoM Cost Trend | Month-over-month change in total paid amount |

## SQL Highlights

- Window functions (`LAG`) for month-over-month trend analysis
- Conditional aggregation for approval/denial breakdowns
- `DATE_TRUNC` for period-based grouping
- Provider performance benchmarking with multi-metric ranking

## Tech Stack

- **Python**: pandas, numpy
- **SQL**: Snowflake-compatible (also runs on PostgreSQL)
- **BI Layer**: Designed to feed Power BI dashboards
- **Data Volume**: 50K synthetic claims records (production equivalent: 20M+)
