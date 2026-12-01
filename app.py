from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


# -------------------------------------------------------------------
# ProcureSight | Procurement & Inventory Intelligence
# Synthetic portfolio case study
# -------------------------------------------------------------------

st.set_page_config(
    page_title="ProcureSight | Procurement Intelligence",
    page_icon="📦",
    layout="wide",
)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

# The synthetic inventory snapshot is dated 30-Nov-2026.
# Treat the following day as the reporting/as-of date.
AS_OF_DATE = pd.Timestamp("2026-12-01")


@st.cache_data
def load_data():
    """Load the six source CSV files used by the dashboard."""
    required_files = [
        "suppliers.csv",
        "materials.csv",
        "purchase_orders.csv",
        "po_items.csv",
        "goods_receipts.csv",
        "inventory_snapshot.csv",
    ]
    missing = [name for name in required_files if not (DATA / name).exists()]
    if missing:
        raise FileNotFoundError(
            "Missing required data file(s): "
            + ", ".join(missing)
            + f". Make sure the CSV files are inside: {DATA}"
        )

    suppliers = pd.read_csv(DATA / "suppliers.csv")
    materials = pd.read_csv(DATA / "materials.csv")
    pos = pd.read_csv(
        DATA / "purchase_orders.csv",
        parse_dates=["po_date", "expected_delivery_date"],
    )
    items = pd.read_csv(DATA / "po_items.csv")
    receipts = pd.read_csv(
        DATA / "goods_receipts.csv",
        parse_dates=["receipt_date"],
    )
    inv = pd.read_csv(
        DATA / "inventory_snapshot.csv",
        parse_dates=["snapshot_date"],
    )

    return suppliers, materials, pos, items, receipts, inv


suppliers, materials, pos, items, receipts, inv = load_data()


# -------------------------------------------------------------------
# Receipt reconciliation and PO-level delivery status
# -------------------------------------------------------------------

received_by_item = receipts.groupby("po_item_id", as_index=False).agg(
    received_quantity=("received_quantity", "sum"),
    latest_receipt_date=("receipt_date", "max"),
)

item_status = items.merge(
    received_by_item,
    on="po_item_id",
    how="left",
)

item_status["received_quantity"] = (
    item_status["received_quantity"].fillna(0)
)
item_status["latest_receipt_date"] = pd.to_datetime(
    item_status["latest_receipt_date"]
)

item_status["is_fully_received"] = (
    item_status["received_quantity"] >= item_status["ordered_quantity"]
)
item_status["short_quantity"] = (
    item_status["ordered_quantity"] - item_status["received_quantity"]
).clip(lower=0)

po_receipt = item_status.groupby("po_id", as_index=False).agg(
    total_ordered_qty=("ordered_quantity", "sum"),
    total_received_qty=("received_quantity", "sum"),
    fully_received_lines=("is_fully_received", "sum"),
    line_count=("po_item_id", "count"),
    latest_receipt_date=("latest_receipt_date", "max"),
    open_short_qty=("short_quantity", "sum"),
)

po_receipt["is_fully_received"] = (
    po_receipt["fully_received_lines"] == po_receipt["line_count"]
)

# A PO's actual completion date is only populated when every line is
# fully received. Partial receipts remain visible as latest_receipt_date.
po_receipt["actual_completion_date"] = po_receipt[
    "latest_receipt_date"
].where(po_receipt["is_fully_received"])

po = (
    pos.merge(suppliers, on="supplier_id", how="left")
    .merge(po_receipt, on="po_id", how="left")
)

po["po_value"] = po["po_id"].map(
    items.groupby("po_id")["line_value"].sum()
)
po["actual_completion_date"] = pd.to_datetime(
    po["actual_completion_date"]
)
po["latest_receipt_date"] = pd.to_datetime(
    po["latest_receipt_date"]
)

po["days_late"] = (
    po["actual_completion_date"] - po["expected_delivery_date"]
).dt.days

po["delivery_outcome"] = np.select(
    [
        po["is_fully_received"] & (po["days_late"] <= 0),
        po["is_fully_received"] & (po["days_late"] > 0),
        (~po["is_fully_received"])
        & (po["expected_delivery_date"] < AS_OF_DATE),
    ],
    ["On time", "Late", "Overdue open"],
    default="In progress",
)

po["month"] = po["po_date"].dt.to_period("M").astype(str)


# -------------------------------------------------------------------
# Item/material analytical view
# -------------------------------------------------------------------

item_view = items.merge(
    pos[
        [
            "po_id",
            "supplier_id",
            "po_date",
            "expected_delivery_date",
            "po_status",
            "buyer_team",
        ]
    ],
    on="po_id",
    how="left",
)

item_view = item_view.merge(
    suppliers[["supplier_id", "supplier_name", "supplier_category"]],
    on="supplier_id",
    how="left",
)

item_view = item_view.merge(
    materials[
        ["material_id", "material_name", "material_category", "standard_unit_cost"]
    ],
    on="material_id",
    how="left",
)

item_view["price_variance_pct"] = (
    (
        item_view["unit_price"] - item_view["standard_unit_cost"]
    )
    / item_view["standard_unit_cost"]
    * 100
).round(1)


# -------------------------------------------------------------------
# Styling
# -------------------------------------------------------------------

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }
    [data-testid="stMetric"] {
        background: linear-gradient(
            135deg,
            rgba(40,70,100,.12),
            rgba(50,120,130,.08)
        );
        padding: 14px 16px;
        border-radius: 13px;
        border: 1px solid rgba(120,140,160,.18);
    }
    div[data-testid="stDataFrame"] {
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -------------------------------------------------------------------
# Header
# -------------------------------------------------------------------

st.title("📦 ProcureSight")
st.caption(
    "Procurement & Inventory Intelligence | Automotive Components "
    "Manufacturing | Synthetic portfolio case study"
)
st.markdown(
    "Monitor purchasing performance, identify supplier delivery risks, "
    "and prioritise inventory replenishment decisions."
)


# -------------------------------------------------------------------
# Sidebar filters
# -------------------------------------------------------------------

st.sidebar.header("Analysis filters")

date_min = pos["po_date"].min().date()
date_max = pos["po_date"].max().date()

date_range = st.sidebar.date_input(
    "PO date range",
    value=(date_min, date_max),
    min_value=date_min,
    max_value=date_max,
)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date = pd.Timestamp(date_range[0])
    end_date = pd.Timestamp(date_range[1])
else:
    start_date = pd.Timestamp(date_min)
    end_date = pd.Timestamp(date_max)

supplier_options = ["All suppliers"] + sorted(
    suppliers["supplier_name"].dropna().unique().tolist()
)
selected_supplier = st.sidebar.selectbox(
    "Supplier",
    supplier_options,
)

category_options = ["All categories"] + sorted(
    materials["material_category"].dropna().unique().tolist()
)
selected_category = st.sidebar.selectbox(
    "Material category",
    category_options,
)

team_options = ["All buyer teams"] + sorted(
    pos["buyer_team"].dropna().unique().tolist()
)
selected_team = st.sidebar.selectbox(
    "Buyer team",
    team_options,
)


# -------------------------------------------------------------------
# Apply filters
# -------------------------------------------------------------------

filtered_po = po[
    (po["po_date"] >= start_date)
    & (po["po_date"] < end_date + pd.Timedelta(days=1))
].copy()

if selected_supplier != "All suppliers":
    filtered_po = filtered_po[
        filtered_po["supplier_name"] == selected_supplier
    ]

if selected_team != "All buyer teams":
    filtered_po = filtered_po[
        filtered_po["buyer_team"] == selected_team
    ]

filtered_ids = set(filtered_po["po_id"])

filtered_items = item_view[
    item_view["po_id"].isin(filtered_ids)
].copy()

if selected_category != "All categories":
    filtered_items = filtered_items[
        filtered_items["material_category"] == selected_category
    ]

    # When a category is selected, only POs containing that category remain
    # in PO-level analyses. Spend is calculated from matching item lines.
    filtered_po = filtered_po[
        filtered_po["po_id"].isin(filtered_items["po_id"].unique())
    ]


# -------------------------------------------------------------------
# Executive KPIs
# -------------------------------------------------------------------

total_spend = filtered_items["line_value"].sum()
po_count = filtered_po["po_id"].nunique()

completed = filtered_po[filtered_po["is_fully_received"]]
on_time_rate = (
    completed["delivery_outcome"].eq("On time").mean() * 100
    if len(completed) > 0
    else 0
)

overdue_open = filtered_po["delivery_outcome"].eq("Overdue open").sum()

# This is deliberately the full PO value for POs not fully received,
# not just the remaining undelivered line value.
open_value = filtered_po.loc[
    ~filtered_po["is_fully_received"], "po_value"
].sum()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Procurement spend", f"₹{total_spend / 1e6:,.2f}M")
k2.metric("Purchase orders", f"{po_count:,}")
k3.metric("On-time delivery (completed POs)", f"{on_time_rate:.1f}%")
k4.metric("Overdue open POs", f"{overdue_open:,}")
k5.metric("Open PO value", f"₹{open_value / 1e6:,.2f}M")

st.caption(
    "Metrics respond to the selected filters. On-time delivery is calculated "
    "only among fully received POs. Open PO value is the full value of POs "
    "that are not fully received, not the remaining undelivered value. "
    f"Overdue status is assessed as of {AS_OF_DATE:%d %b %Y}."
)


# -------------------------------------------------------------------
# Tabs
# -------------------------------------------------------------------

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "Executive overview",
        "Supplier performance",
        "PO control tower",
        "Inventory actions",
    ]
)


# -------------------------------------------------------------------
# Tab 1: Executive overview
# -------------------------------------------------------------------

with tab1:
    left, right = st.columns([1.45, 1])

    with left:
        monthly = filtered_items.copy()
        monthly["month"] = (
            pd.to_datetime(monthly["po_date"]).dt.to_period("M").astype(str)
        )

        trend = (
            monthly.groupby("month", as_index=False)["line_value"]
            .sum()
            .sort_values("month")
        )

        fig = px.area(
            trend,
            x="month",
            y="line_value",
            markers=True,
            title="Monthly procurement spend",
            labels={
                "month": "PO month",
                "line_value": "Spend (₹)",
            },
        )
        fig.update_layout(
            margin=dict(l=10, r=10, t=50, b=10),
            height=330,
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        outcomes = (
            filtered_po["delivery_outcome"]
            .value_counts()
            .rename_axis("outcome")
            .reset_index(name="purchase_orders")
        )

        fig = px.pie(
            outcomes,
            names="outcome",
            values="purchase_orders",
            hole=0.58,
            title="PO status (all purchase orders)",
        )
        fig.update_layout(
            margin=dict(l=10, r=10, t=50, b=10),
            height=330,
            legend_title="",
        )
        st.plotly_chart(fig, use_container_width=True)

        st.caption(
            "The status chart includes all POs. The on-time KPI above uses "
            "completed POs only, so the percentages have different denominators."
        )

    a, b = st.columns(2)

    with a:
        cat = (
            filtered_items.groupby("material_category", as_index=False)[
                "line_value"
            ]
            .sum()
            .sort_values("line_value", ascending=False)
        )

        fig = px.bar(
            cat,
            x="material_category",
            y="line_value",
            title="Spend by material category",
            labels={
                "material_category": "Material category",
                "line_value": "Spend (₹)",
            },
        )
        fig.update_layout(
            margin=dict(l=10, r=10, t=50, b=100),
            height=340,
            xaxis_tickangle=-25,
        )
        st.plotly_chart(fig, use_container_width=True)

    with b:
        topm = (
            filtered_items.groupby("material_name", as_index=False)["line_value"]
            .sum()
            .nlargest(10, "line_value")
        )

        fig = px.bar(
            topm.sort_values("line_value"),
            x="line_value",
            y="material_name",
            orientation="h",
            title="Top 10 materials by procurement spend",
            labels={
                "line_value": "Spend (₹)",
                "material_name": "Material",
            },
        )
        fig.update_layout(
            margin=dict(l=10, r=10, t=50, b=10),
            height=340,
        )
        st.plotly_chart(fig, use_container_width=True)


# -------------------------------------------------------------------
# Tab 2: Supplier performance
# -------------------------------------------------------------------

with tab2:
    st.subheader("Which suppliers need attention?")

    # Supplier PO counts/statuses are based on filtered POs.
    # Supplier PO value is based on matching filtered item lines, so it
    # respects the material-category filter as well.
    supplier_spend = (
        filtered_items.groupby("supplier_id", as_index=False)["line_value"]
        .sum()
        .rename(columns={"line_value": "po_value"})
    )

    sup_perf = (
        filtered_po.groupby(
            ["supplier_id", "supplier_name"],
            as_index=False,
        )
        .agg(
            po_count=("po_id", "nunique"),
            completed_pos=("is_fully_received", "sum"),
            on_time_pos=(
                "delivery_outcome",
                lambda values: (values == "On time").sum(),
            ),
            late_pos=(
                "delivery_outcome",
                lambda values: (values == "Late").sum(),
            ),
            overdue_open=(
                "delivery_outcome",
                lambda values: (values == "Overdue open").sum(),
            ),
        )
        .merge(supplier_spend, on="supplier_id", how="left")
    )

    sup_perf["po_value"] = sup_perf["po_value"].fillna(0)

    sup_perf["on_time_rate_pct"] = np.where(
        sup_perf["completed_pos"] > 0,
        sup_perf["on_time_pos"] / sup_perf["completed_pos"] * 100,
        np.nan,
    ).round(1)

    sup_perf = sup_perf.merge(
        suppliers[
            [
                "supplier_id",
                "supplier_category",
                "region",
                "supplier_tier",
            ]
        ],
        on="supplier_id",
        how="left",
    )

    l, r = st.columns([1.2, 1])

    with l:
        plot = (
            sup_perf.dropna(subset=["on_time_rate_pct"])
            .sort_values("on_time_rate_pct")
            .head(15)
        )

        fig = px.bar(
            plot,
            x="on_time_rate_pct",
            y="supplier_name",
            orientation="h",
            color="on_time_rate_pct",
            hover_data={
                "completed_pos": True,
                "po_count": True,
                "on_time_pos": True,
                "late_pos": True,
                "on_time_rate_pct": ":.1f",
            },
            title="15 lowest on-time delivery suppliers",
            labels={
                "on_time_rate_pct": "On-time rate (%)",
                "supplier_name": "Supplier",
                "completed_pos": "Completed POs",
                "po_count": "Total POs",
                "on_time_pos": "On-time POs",
                "late_pos": "Late POs",
            },
        )
        fig.update_layout(
            height=470,
            margin=dict(l=10, r=10, t=50, b=10),
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig, use_container_width=True)

    with r:
        scatter_data = sup_perf.dropna(subset=["on_time_rate_pct"])

        fig = px.scatter(
            scatter_data,
            x="po_count",
            y="on_time_rate_pct",
            size="po_value",
            color="supplier_category",
            hover_name="supplier_name",
            hover_data={
                "completed_pos": True,
                "on_time_pos": True,
                "late_pos": True,
                "po_count": True,
                "po_value": ":,.0f",
            },
            title="Supplier reliability vs. PO volume",
            labels={
                "po_count": "Number of POs",
                "on_time_rate_pct": "On-time rate (%)",
                "po_value": "Filtered PO value (₹)",
                "completed_pos": "Completed POs",
                "on_time_pos": "On-time POs",
                "late_pos": "Late POs",
            },
        )
        fig.update_layout(
            height=470,
            margin=dict(l=10, r=10, t=50, b=10),
        )
        st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Supplier on-time rate = on-time fully received POs ÷ all fully "
        "received POs for that supplier. Hover over a supplier to inspect "
        "the completed-PO sample size. Open POs are excluded from this rate."
    )

    st.dataframe(
        sup_perf.sort_values(
            ["overdue_open", "on_time_rate_pct"],
            ascending=[False, True],
            na_position="last",
        ),
        use_container_width=True,
        hide_index=True,
        column_config={
            "po_value": st.column_config.NumberColumn(
                "PO value (₹)",
                format="₹%.0f",
            ),
            "on_time_rate_pct": st.column_config.NumberColumn(
                "On-time rate",
                format="%.1f%%",
            ),
        },
    )


# -------------------------------------------------------------------
# Tab 3: PO control tower
# -------------------------------------------------------------------

with tab3:
    st.subheader("Purchase order control tower")

    status_filter = st.multiselect(
        "Delivery outcome",
        ["On time", "Late", "Overdue open", "In progress"],
        default=["Late", "Overdue open", "In progress"],
    )

    po_table = filtered_po[
        filtered_po["delivery_outcome"].isin(status_filter)
    ].copy()

    # Days overdue is meaningful for overdue open POs. For other statuses,
    # leave it blank rather than showing a misleading elapsed-day value.
    po_table["days_past_due"] = np.where(
        po_table["delivery_outcome"] == "Overdue open",
        (AS_OF_DATE - po_table["expected_delivery_date"]).dt.days.clip(lower=0),
        np.nan,
    )

    display_cols = [
        "po_id",
        "supplier_name",
        "supplier_category",
        "po_date",
        "expected_delivery_date",
        "latest_receipt_date",
        "actual_completion_date",
        "delivery_outcome",
        "days_past_due",
        "po_value",
        "buyer_team",
    ]

    st.dataframe(
        po_table[display_cols].sort_values(
            ["delivery_outcome", "expected_delivery_date"]
        ),
        use_container_width=True,
        hide_index=True,
        column_config={
            "po_value": st.column_config.NumberColumn(
                "PO value (₹)",
                format="₹%.0f",
            ),
            "po_date": st.column_config.DateColumn("PO date"),
            "expected_delivery_date": st.column_config.DateColumn(
                "Expected delivery"
            ),
            "latest_receipt_date": st.column_config.DateColumn(
                "Latest receipt date"
            ),
            "actual_completion_date": st.column_config.DateColumn(
                "Actual completion date"
            ),
            "days_past_due": st.column_config.NumberColumn(
                "Days overdue",
                format="%.0f",
            ),
        },
    )

    csv = po_table[display_cols].to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download filtered PO exception list",
        csv,
        "po_exceptions.csv",
        "text/csv",
    )

    st.caption(
        "Latest receipt date is shown even for partially received POs. "
        "Actual completion date is populated only when all PO lines are "
        "fully received. Days overdue is shown only for overdue open POs."
    )


# -------------------------------------------------------------------
# Tab 4: Inventory actions
# -------------------------------------------------------------------

with tab4:
    st.subheader(
        "Which materials need a replenishment or stock review?"
    )

    inv_view = inv.merge(
        materials[
            ["material_id", "material_name", "material_category"]
        ],
        on="material_id",
        how="left",
    )

    # Reconcile open quantities from PO line ordered quantities less
    # recorded goods receipts, grouped by material. This replaces the
    # independent snapshot open_po_quantity field for dashboard decisions.
    material_open_qty = (
        item_status.groupby("material_id", as_index=False)["short_quantity"]
        .sum()
        .rename(columns={"short_quantity": "open_po_quantity_from_lines"})
    )

    inv_view = inv_view.merge(
        material_open_qty,
        on="material_id",
        how="left",
    )

    inv_view["open_po_quantity_from_lines"] = (
        inv_view["open_po_quantity_from_lines"].fillna(0)
    )

    # Keep the original snapshot quantity for transparency, but use the
    # receipt-reconciled quantity for projected stock and action rules.
    if "open_po_quantity" in inv_view.columns:
        inv_view = inv_view.rename(
            columns={
                "open_po_quantity": "snapshot_open_po_quantity"
            }
        )

    inv_view["open_po_quantity"] = inv_view[
        "open_po_quantity_from_lines"
    ]

    inv_view["projected_stock"] = (
        inv_view["on_hand_units"] + inv_view["open_po_quantity"]
    )

    inv_view["reorder_gap"] = (
        inv_view["reorder_point_units"] - inv_view["projected_stock"]
    ).clip(lower=0)

    # Classify stock risk using both on-hand and receipt-reconciled open PO quantity.
    # The order matters: low on-hand stock is not automatically a new-PO requirement
    # when incoming quantities are already sufficient to cover the reorder point.
    inv_view["action"] = np.select(
        [
            (
                (inv_view["on_hand_units"] <= inv_view["safety_stock_units"])
                & (inv_view["projected_stock"] < inv_view["reorder_point_units"])
            ),
            (
                (inv_view["on_hand_units"] <= inv_view["safety_stock_units"])
                & (inv_view["projected_stock"] >= inv_view["reorder_point_units"])
            ),
            inv_view["projected_stock"] < inv_view["reorder_point_units"],
            inv_view["on_hand_units"] > inv_view["reorder_point_units"] * 2.5,
        ],
        [
            "URGENT: stock below reorder point — expedite or source",
            "Critical: verify incoming PO / arrival timing",
            "Raise replenishment PO",
            "Review excess / slow-moving stock",
        ],
        default="Monitor",
    )

    if selected_category != "All categories":
        inv_view = inv_view[
            inv_view["material_category"] == selected_category
        ]

    critical = inv_view[
        inv_view["action"].str.startswith(("URGENT", "Critical"))
    ]
    reorder = inv_view[
        inv_view["action"].str.startswith("Raise")
    ]
    excess = inv_view[
        inv_view["action"].str.startswith("Review")
    ]

    c1, c2, c3 = st.columns(3)
    c1.metric("Critical materials", f"{len(critical):,}")
    c2.metric("Replenishment candidates", f"{len(reorder):,}")
    c3.metric("Excess stock candidates", f"{len(excess):,}")

    st.markdown("**Prioritised action list**")

    action_list = (
        inv_view[inv_view["action"] != "Monitor"]
        .sort_values(
            ["action", "reorder_gap"],
            ascending=[True, False],
        )
    )

    inventory_columns = [
        "material_id",
        "material_name",
        "material_category",
        "on_hand_units",
        "open_po_quantity",
        "reorder_point_units",
        "safety_stock_units",
        "days_of_inventory",
        "inventory_value",
        "action",
    ]

    st.dataframe(
        action_list[inventory_columns],
        use_container_width=True,
        hide_index=True,
        column_config={
            "inventory_value": st.column_config.NumberColumn(
                "Inventory value (₹)",
                format="₹%.0f",
            ),
            "open_po_quantity": st.column_config.NumberColumn(
                "Open PO quantity (receipt-reconciled)",
                format="%d",
            ),
        },
    )

    st.caption(
        "Projected stock = on-hand units + outstanding PO-line quantity "
        "(ordered quantity less recorded goods receipts). This is a "
        "simplified screening rule; it does not account for demand "
        "variability, lead-time demand, MOQ, scheduled consumption, or "
        "whether open orders will arrive before stock is depleted. "
        "The original inventory snapshot open-PO quantity is not used "
        "for these action rules."
    )


# -------------------------------------------------------------------
# Footer / usage notes
# -------------------------------------------------------------------

st.divider()
st.markdown("**How to use this dashboard**")
st.write(
    "1. Filter the PO date range, supplier, buyer team and material category. "
    "2. Review supplier reliability and overdue purchase orders. "
    "3. Use the inventory action list to prioritise stock-risk conversations. "
    "4. Export the filtered PO exception list for follow-up."
)

st.caption(
    "Portfolio simulation only. All companies, suppliers, purchase orders, "
    "receipts and inventory values are synthetic. No real purchasing "
    "decisions should be made from this dataset."
)
