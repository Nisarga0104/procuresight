# ProcureSight — Procurement & Inventory Intelligence

**An interactive procurement analytics and inventory risk monitoring dashboard built with Python, Streamlit, SQL and synthetic manufacturing data.**

[**Live Dashboard**](https://procuresight-dashboard.streamlit.app) · [**GitHub Repository**](https://github.com/Nisarga0104/ProcureSight)

> **Portfolio project notice:** ProcureSight is a simulated business case based entirely on synthetic data. It does not use real company, supplier, purchase-order or inventory records.

## Project Overview

ProcureSight is designed around procurement and inventory management challenges in a fictional automotive components manufacturer.

It helps an operations team explore procurement spending, monitor supplier delivery performance, identify purchase-order exceptions and flag inventory risks that may require attention.

The project combines relational data modelling, SQL analysis, Python data processing and an interactive Streamlit dashboard.

## Dashboard Preview

<!-- Add your screenshots to the assets/screenshots/ folder using these filenames. -->

### 1. Executive Overview

![Executive Overview](assets/screenshots/executive-overview.png)

Tracks procurement spend, purchase-order volume, delivery outcomes, category-wise spending and top materials.

### 2. Supplier Performance

![Supplier Performance](assets/screenshots/supplier-performance.png)

Compares supplier delivery reliability, completed PO performance, procurement volume and supplier-level exceptions.

### 3. PO Control Tower

![PO Control Tower](assets/screenshots/po-control-tower.png)

Provides a filterable purchase-order exception register to investigate overdue, late and in-progress orders, with CSV export.

### 4. Inventory Actions

![Inventory Actions](assets/screenshots/inventory-actions.png)

Highlights critical stock risks, replenishment candidates and excess-stock review opportunities using inventory and outstanding purchase-order quantities.

## Business Questions

The dashboard addresses six practical business questions:

1. How much are we spending, and how is procurement spend changing over time?
2. Which suppliers have the weakest on-time delivery performance?
3. Which purchase orders are overdue, late or still in progress?
4. Which material categories and materials account for the largest share of procurement spend?
5. Which materials are below safety-stock or reorder thresholds?
6. Which exceptions should a buyer or planner investigate first?

## Key Features

- **Executive overview:** Procurement spend trends, delivery outcomes, category analysis and top materials.
- **Supplier scorecards:** Supplier-level delivery performance, PO volume and reliability comparisons.
- **PO exception tracking:** Filterable purchase-order control tower with downloadable CSV records.
- **Inventory risk monitoring:** Critical material identification, projected-stock analysis and excess-stock review.
- **Interactive filters:** PO date range, supplier, material category and buyer team.
- **Data validation:** Supporting validation script and dataset profile.

## Dataset Overview

The project uses six synthetic CSV datasets:

| Dataset | Records |
|---|---:|
| Suppliers | 85 |
| Materials | 280 |
| Purchase Orders | 5,200 |
| PO Items | 9,777 |
| Goods Receipts | 10,433 |
| Inventory Snapshot | 280 |

**Data coverage:** 1 December 2025 – 30 November 2026.

The inventory snapshot is dated 30 November 2026.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and analytical logic |
| Pandas & NumPy | Data transformation and calculations |
| Streamlit | Interactive dashboard application |
| Plotly | Interactive charts and visualisations |
| SQL | Relational data modelling and analytical queries |
| CSV | Synthetic source datasets |

The included SQL scripts are PostgreSQL-compatible examples. The live dashboard reads the CSV files directly; a database server is not required.

## Repository Structure

```text
ProcureSight/
├── app.py
├── validate_data.py
├── requirements.txt
├── README.md
├── dataset_profile.json
├── .gitignore
│
├── data/
│   ├── suppliers.csv
│   ├── materials.csv
│   ├── purchase_orders.csv
│   ├── po_items.csv
│   ├── goods_receipts.csv
│   └── inventory_snapshot.csv
│
├── sql/
│   ├── 01_schema.sql
│   ├── 02_procurement_analysis.sql
│   └── 03_inventory_analysis.sql
│
├── docs/
│   ├── business_case.md
│   ├── data_dictionary.md
│   ├── kpi_definitions.md
│   └── interview_walkthrough.md
│
└── assets/
    └── screenshots/
        ├── executive-overview.png
        ├── supplier-performance.png
        ├── po-control-tower.png
        └── inventory-actions.png
```

## Run Locally

### Prerequisites

- Python 3.10 or later
- Git (optional, for cloning the repository)

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/Nisarga0104/ProcureSight.git
cd ProcureSight
```

**2. Create a virtual environment**

```bash
python -m venv .venv
```

**3. Activate the environment**

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

**4. Install dependencies**

```bash
pip install -r requirements.txt
```

**5. Launch the dashboard**

```bash
streamlit run app.py
```

The dashboard will open in your browser. It reads its source CSV files from the `data/` directory.

## Important Analytical Assumptions & Limitations

- Procurement spend is calculated as ordered quantity × unit price, before taxes and freight.
- A purchase order is treated as fully received only when every PO line's cumulative received quantity meets or exceeds its ordered quantity.
- On-time delivery is evaluated at PO level using the final completion date compared with the expected delivery date. Only completed purchase orders contribute to the completed-PO on-time KPI.
- An open purchase order is considered overdue when its expected delivery date is before the dashboard's as-of date of 1 December 2026.
- Projected inventory is calculated using on-hand quantity plus outstanding purchase-order quantity.
- Inventory action rules are simplified screening rules. They do not model demand variability, lead-time demand, minimum order quantities, reservations or scheduled production consumption.
- Incoming purchase orders are not guaranteed to arrive before stock is exhausted. Inventory flags should therefore be treated as investigation priorities, not definitive procurement instructions.
- All records and analytical results are synthetic and intended for portfolio demonstration.

## Project Documentation

Additional project documentation is available in the repository:

- [Business Case](docs/business_case.md)
- [Data Dictionary](docs/data_dictionary.md)
- [KPI Definitions](docs/kpi_definitions.md)
- [Interview Walkthrough](docs/interview_walkthrough.md)

## Suggested Resume Description

**ProcureSight — Procurement & Inventory Performance Analytics**  
*Python | SQL | Streamlit | Pandas | Plotly*

- Developed an interactive procurement analytics dashboard using synthetic manufacturing data to analyse purchase-order spend, supplier delivery performance, overdue orders and inventory risk.
- Modelled supplier, material, purchase-order, PO-line and goods-receipt data to calculate purchase-order completion status and on-time delivery metrics.
- Built supplier performance scorecards, purchase-order exception tracking and inventory risk flags to support procurement follow-up prioritisation.

## Future Enhancements

- Introduce lead-time variability and demand-based safety-stock calculations.
- Add supplier price variance and supplier concentration analysis.
- Add automated tests for data quality and KPI calculations.
- Develop an optional Power BI version of the dashboard.

---

**Created as an independent portfolio project to demonstrate procurement analytics, SQL, Python data processing and operational reporting skills.**