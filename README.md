# ProcureSight — Procurement & Inventory Intelligence

**Portfolio case study | Automotive components manufacturing | Synthetic data**

ProcureSight is an interactive analytics project designed around practical procurement and inventory questions in a fictional automotive components manufacturer. It combines purchase-order transactions, supplier records, goods receipts and an inventory snapshot to help an operations team identify delivery exceptions, supplier reliability concerns, procurement spend patterns and stock replenishment candidates.

> **Data integrity note:** Every supplier, material, purchase order, receipt and inventory value in this repository is synthetic. This is a portfolio simulation, not real employment or company data.

## Business questions

1. How much are we spending, and how is procurement spend changing over time?
2. Which suppliers have the weakest on-time delivery performance?
3. Which purchase orders are overdue, late or still in progress?
4. Which material categories and materials account for the largest share of spend?
5. Which materials are below safety stock or reorder thresholds?
6. Which exceptions should a buyer or planner investigate first?

## Dashboard

The Streamlit dashboard has four interactive views:

- **Executive overview:** spend trend, delivery outcome mix, category spend and top materials.
- **Supplier performance:** supplier on-time delivery rate, PO volume, spend and exception counts.
- **PO control tower:** filterable PO exception register with CSV export.
- **Inventory actions:** critical stock, replenishment candidates and excess-stock review list.

Filters include PO date range, supplier, material category and buyer team.

## Tech stack

- Python, pandas and NumPy for data preparation and analytical transformations
- SQL (PostgreSQL-compatible) for relational analysis examples
- Power BI can be used as an optional second visual layer; the included interactive dashboard runs in Streamlit
- Plotly for interactive charts

## Run locally

Python 3.10+ recommended.

```bash
# 1. Create and activate a virtual environment
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch dashboard
streamlit run app.py
```

The dashboard reads CSV files from `data/`. No database server or API key is required.

## Repository structure

```text
ProcureSight/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   ├── suppliers.csv
│   ├── materials.csv
│   ├── purchase_orders.csv
│   ├── po_items.csv
│   ├── goods_receipts.csv
│   └── inventory_snapshot.csv
├── sql/
│   ├── 01_schema.sql
│   ├── 02_procurement_analysis.sql
│   └── 03_inventory_analysis.sql
└── docs/
    ├── business_case.md
    ├── data_dictionary.md
    ├── kpi_definitions.md
    └── interview_walkthrough.md
```

## Important analytical assumptions

- PO spend is calculated as ordered quantity × unit price, before taxes and freight.
- A PO is treated as fully received only when every PO line's cumulative received quantity meets or exceeds its ordered quantity.
- On-time delivery is evaluated at PO level using the latest receipt date across all lines compared with the PO expected delivery date. A completed PO is on time when the final completion date is on or before the expected date.
- An open PO is overdue when its expected delivery date is before the dashboard's as-of date (1 December 2026).
- The inventory action list uses a simplified projected-stock rule: on-hand quantity + open PO quantity. It does not model demand variability, lead-time demand, minimum order quantities, reservations or scheduled production consumption.
- The dashboard's inventory snapshot is dated 30 November 2026. PO history spans 1 December 2025 to 30 November 2026.

## Suggested resume entry

**ProcureSight — Procurement & Inventory Performance Analytics | SQL, Python, Streamlit, Plotly**

- Built an interactive procurement analytics dashboard using synthetic manufacturing data to analyse purchase-order spend, supplier delivery performance, overdue orders and inventory risk.
- Modelled supplier, material, purchase-order, PO-line and goods-receipt data to calculate PO completion status and on-time delivery metrics.
- Developed filterable supplier scorecards, PO exception tracking and inventory replenishment flags to support prioritisation of procurement follow-ups.

Only list tools and analysis you can explain confidently in an interview. Clearly identify the dataset as synthetic.

## Next improvements

- Rebuild the dashboard in Power BI and include a `.pbix` file if you want to demonstrate Power BI specifically.
- Add lead-time variability and demand-based safety stock calculations.
- Add price variance trends and supplier concentration analysis.
- Add unit tests for data quality and KPI calculations.
