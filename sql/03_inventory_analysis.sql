-- Inventory replenishment candidates using on-hand + open PO quantity
SELECT i.material_id, m.material_name, m.material_category,
       i.on_hand_units, i.open_po_quantity,
       i.on_hand_units + i.open_po_quantity AS projected_stock,
       i.reorder_point_units, i.safety_stock_units,
       CASE
         WHEN i.on_hand_units <= i.safety_stock_units THEN 'URGENT: review shortage risk'
         WHEN i.on_hand_units + i.open_po_quantity < i.reorder_point_units THEN 'Raise / expedite replenishment'
         WHEN i.on_hand_units > i.reorder_point_units * 2.5 THEN 'Review excess stock'
         ELSE 'Monitor'
       END AS recommended_action
FROM inventory_snapshot i
JOIN materials m ON m.material_id = i.material_id
ORDER BY
  CASE
    WHEN i.on_hand_units <= i.safety_stock_units THEN 1
    WHEN i.on_hand_units + i.open_po_quantity < i.reorder_point_units THEN 2
    WHEN i.on_hand_units > i.reorder_point_units * 2.5 THEN 3
    ELSE 4
  END,
  i.on_hand_units ASC;

-- Inventory value by material category
SELECT m.material_category,
       SUM(i.inventory_value) AS inventory_value
FROM inventory_snapshot i
JOIN materials m ON m.material_id = i.material_id
GROUP BY m.material_category
ORDER BY inventory_value DESC;
