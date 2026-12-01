# Data dictionary

All data is generated for this portfolio project. IDs are synthetic keys.

| File | Grain | Purpose |
|---|---|---|
| suppliers.csv | One row per supplier | Supplier profile and segmentation |
| materials.csv | One row per material | Material attributes, standard cost and planning thresholds |
| purchase_orders.csv | One row per PO header | Supplier, dates, status and buyer team |
| po_items.csv | One row per PO line | Ordered material, quantity, unit price and line value |
| goods_receipts.csv | One row per receipt transaction | Partial or full quantities received against PO lines |
| inventory_snapshot.csv | One row per material at 30 Nov 2026 | On-hand stock, open PO quantity and planning thresholds |

## Relationships

- `purchase_orders.supplier_id` → `suppliers.supplier_id`
- `po_items.po_id` → `purchase_orders.po_id`
- `po_items.material_id` → `materials.material_id`
- `goods_receipts.po_item_id` → `po_items.po_item_id`
- `inventory_snapshot.material_id` → `materials.material_id`

## Important fields

- `expected_delivery_date`: planned PO delivery date.
- `receipt_date`: date of a goods-receipt transaction; one PO line can have multiple receipts.
- `received_quantity`: quantity received in that receipt transaction.
- `ordered_quantity`: quantity ordered on a PO line.
- `line_value`: ordered quantity multiplied by unit price.
- `standard_unit_cost`: synthetic reference cost for price variance analysis.
- `open_po_quantity`: synthetic outstanding quantity expected from open purchase orders, included in the inventory snapshot.
- `days_of_inventory`: on-hand units divided by average daily demand.

## Data quality checks to perform

1. Confirm all PO supplier IDs exist in suppliers.
2. Confirm all PO item PO IDs and material IDs have matching parent records.
3. Confirm goods receipt PO item IDs exist.
4. Check for negative quantities and negative prices.
5. Reconcile line value to ordered quantity × unit price.
6. Check for receipts dated before the PO date.
7. Identify POs with zero or partial receipt quantities.
