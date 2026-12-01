-- 1. Procurement spend by month and material category
SELECT DATE_TRUNC('month', po.po_date)::date AS po_month,
       m.material_category,
       SUM(pi.line_value) AS procurement_spend
FROM purchase_orders po
JOIN po_items pi ON pi.po_id = po.po_id
JOIN materials m ON m.material_id = pi.material_id
GROUP BY 1, 2
ORDER BY 1, 2;

-- 2. PO-level receipt completion and on-time delivery
WITH item_receipts AS (
    SELECT pi.po_item_id, pi.po_id, pi.ordered_quantity,
           COALESCE(SUM(gr.received_quantity), 0) AS received_quantity,
           MAX(gr.receipt_date) AS last_receipt_date
    FROM po_items pi
    LEFT JOIN goods_receipts gr ON gr.po_item_id = pi.po_item_id
    GROUP BY pi.po_item_id, pi.po_id, pi.ordered_quantity
),
po_completion AS (
    SELECT po_id,
           BOOL_AND(received_quantity >= ordered_quantity) AS is_fully_received,
           MAX(last_receipt_date) AS actual_completion_date,
           SUM(GREATEST(ordered_quantity - received_quantity, 0)) AS outstanding_units
    FROM item_receipts
    GROUP BY po_id
)
SELECT po.po_id, s.supplier_name, po.expected_delivery_date,
       pc.actual_completion_date, pc.is_fully_received,
       CASE WHEN pc.is_fully_received AND pc.actual_completion_date <= po.expected_delivery_date
            THEN 'On time'
            WHEN pc.is_fully_received THEN 'Late'
            WHEN po.expected_delivery_date < DATE '2026-12-01' THEN 'Overdue open'
            ELSE 'In progress' END AS delivery_outcome,
       pc.outstanding_units
FROM purchase_orders po
JOIN suppliers s ON s.supplier_id = po.supplier_id
JOIN po_completion pc ON pc.po_id = po.po_id;

-- 3. Supplier scorecard: on-time rate only uses fully received POs
WITH po_delivery AS (
    SELECT po.po_id, po.supplier_id,
           BOOL_AND(COALESCE(gr_tot.received_quantity,0) >= pi.ordered_quantity) AS fully_received,
           MAX(gr_tot.last_receipt_date) AS completion_date,
           po.expected_delivery_date
    FROM purchase_orders po
    JOIN po_items pi ON pi.po_id = po.po_id
    LEFT JOIN (
        SELECT po_item_id, SUM(received_quantity) AS received_quantity,
               MAX(receipt_date) AS last_receipt_date
        FROM goods_receipts GROUP BY po_item_id
    ) gr_tot ON gr_tot.po_item_id = pi.po_item_id
    GROUP BY po.po_id, po.supplier_id, po.expected_delivery_date
)
SELECT s.supplier_id, s.supplier_name,
       COUNT(*) AS total_pos,
       COUNT(*) FILTER (WHERE pd.fully_received) AS completed_pos,
       ROUND(100.0 * COUNT(*) FILTER (
           WHERE pd.fully_received AND pd.completion_date <= pd.expected_delivery_date
       ) / NULLIF(COUNT(*) FILTER (WHERE pd.fully_received),0), 1) AS on_time_delivery_pct
FROM po_delivery pd
JOIN suppliers s ON s.supplier_id = pd.supplier_id
GROUP BY s.supplier_id, s.supplier_name
ORDER BY on_time_delivery_pct ASC NULLS LAST;

-- 4. PO lines with purchase price above standard cost by more than 10%
SELECT po.po_id, s.supplier_name, m.material_name,
       pi.unit_price, m.standard_unit_cost,
       ROUND(100.0 * (pi.unit_price - m.standard_unit_cost) / NULLIF(m.standard_unit_cost,0), 1) AS price_variance_pct
FROM po_items pi
JOIN purchase_orders po ON po.po_id = pi.po_id
JOIN suppliers s ON s.supplier_id = po.supplier_id
JOIN materials m ON m.material_id = pi.material_id
WHERE pi.unit_price > m.standard_unit_cost * 1.10
ORDER BY price_variance_pct DESC;
