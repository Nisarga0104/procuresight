from pathlib import Path
import pandas as pd

D = Path(__file__).resolve().parent / "data"
sup = pd.read_csv(D/"suppliers.csv")
mat = pd.read_csv(D/"materials.csv")
po = pd.read_csv(D/"purchase_orders.csv")
items = pd.read_csv(D/"po_items.csv")
gr = pd.read_csv(D/"goods_receipts.csv")
inv = pd.read_csv(D/"inventory_snapshot.csv")

checks = {
    "unique supplier IDs": sup.supplier_id.is_unique,
    "unique material IDs": mat.material_id.is_unique,
    "unique PO IDs": po.po_id.is_unique,
    "unique PO item IDs": items.po_item_id.is_unique,
    "all PO supplier IDs valid": po.supplier_id.isin(sup.supplier_id).all(),
    "all PO item PO IDs valid": items.po_id.isin(po.po_id).all(),
    "all PO item material IDs valid": items.material_id.isin(mat.material_id).all(),
    "all receipt item IDs valid": gr.po_item_id.isin(items.po_item_id).all(),
    "all inventory material IDs valid": inv.material_id.isin(mat.material_id).all(),
    "no negative ordered quantities": (items.ordered_quantity >= 0).all(),
    "no negative receipt quantities": (gr.received_quantity >= 0).all(),
    "line values reconcile": ((items.line_value - items.ordered_quantity*items.unit_price).abs() < .02).all()
}
for name, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'} — {name}")
if not all(checks.values()):
    raise SystemExit("One or more data validation checks failed.")
print(f"\nRows: suppliers={len(sup)}, materials={len(mat)}, POs={len(po)}, PO lines={len(items)}, receipts={len(gr)}, inventory={len(inv)}")
