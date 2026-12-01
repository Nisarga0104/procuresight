# KPI definitions

| KPI | Definition | Interpretation / caveat |
|---|---|---|
| Procurement spend | Sum of PO line values in selected PO date window | Ordered value, not necessarily invoiced or paid spend |
| PO count | Distinct PO headers in current filter context | Count of orders, not PO lines |
| On-time delivery % | Fully received POs completed on/before expected date ÷ fully received POs | Excludes open POs from denominator |
| Late completed POs | Fully received POs whose final receipt date is after expected date | PO-level completion uses the latest receipt across all lines |
| Overdue open POs | Not-fully-received POs with expected date before 1 Dec 2026 | Uses fixed as-of date to keep simulation reproducible |
| Open PO value | Full PO value for POs not fully received | Does not deduct partially received value |
| Inventory value | On-hand units × standard unit cost | Approximation; excludes valuation rules and accounting adjustments |
| Days of inventory | On-hand units ÷ average daily demand | Snapshot-based coverage estimate |
| Reorder candidate | On-hand + open PO quantity below reorder point | Simplified screen; does not include forecast consumption or lead-time demand |
| Critical stock | On-hand quantity at or below safety stock | Requires planner review; not an automatic order trigger |
| Excess candidate | On-hand quantity greater than 2.5 × reorder point | Heuristic flag, not a formal excess/obsolete inventory definition |

## Why completed POs are used for on-time delivery

An open PO has not yet reached a final completion date. Counting it as late before the due date or as on-time before receipt would distort supplier performance. The project therefore reports open overdue POs separately and calculates on-time rate only among fully received POs.

## Limitations

A production-grade supply chain KPI model would consider promised-date changes, line-level due dates, partial delivery policy, goods-receipt reversals, quality inspection holds, supplier holidays, lead-time variability, and the exact organisation's OTIF definition.
