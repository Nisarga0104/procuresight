-- PostgreSQL-compatible schema for ProcureSight
CREATE TABLE suppliers (
  supplier_id VARCHAR(10) PRIMARY KEY,
  supplier_name TEXT NOT NULL,
  supplier_category TEXT,
  region TEXT,
  payment_terms_days INTEGER,
  supplier_tier TEXT,
  is_active BOOLEAN
);

CREATE TABLE materials (
  material_id VARCHAR(10) PRIMARY KEY,
  material_name TEXT NOT NULL,
  material_category TEXT,
  unit_of_measure TEXT,
  standard_unit_cost NUMERIC(12,2),
  reorder_point_units INTEGER,
  safety_stock_units INTEGER,
  avg_daily_demand_units NUMERIC(10,2)
);

CREATE TABLE purchase_orders (
  po_id VARCHAR(12) PRIMARY KEY,
  supplier_id VARCHAR(10) REFERENCES suppliers(supplier_id),
  po_date DATE,
  expected_delivery_date DATE,
  currency CHAR(3),
  po_status TEXT,
  buyer_team TEXT
);

CREATE TABLE po_items (
  po_item_id INTEGER PRIMARY KEY,
  po_id VARCHAR(12) REFERENCES purchase_orders(po_id),
  material_id VARCHAR(10) REFERENCES materials(material_id),
  ordered_quantity INTEGER,
  unit_price NUMERIC(12,2),
  line_value NUMERIC(14,2)
);

CREATE TABLE goods_receipts (
  receipt_id VARCHAR(12) PRIMARY KEY,
  po_item_id INTEGER REFERENCES po_items(po_item_id),
  receipt_date DATE,
  received_quantity INTEGER
);

CREATE TABLE inventory_snapshot (
  material_id VARCHAR(10) PRIMARY KEY REFERENCES materials(material_id),
  snapshot_date DATE,
  on_hand_units INTEGER,
  open_po_quantity INTEGER,
  reorder_point_units INTEGER,
  safety_stock_units INTEGER,
  avg_daily_demand_units NUMERIC(10,2),
  days_of_inventory NUMERIC(10,1),
  standard_unit_cost NUMERIC(12,2),
  inventory_value NUMERIC(14,2),
  stock_status TEXT
);
