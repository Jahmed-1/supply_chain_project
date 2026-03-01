SET search_path TO sc;

-- Index on supplier_id for faster joins
CREATE INDEX IF NOT EXISTS idx_po_supplier_id 
ON purchase_orders(supplier_id);

-- Index on product_id in sales table
CREATE INDEX IF NOT EXISTS idx_sales_product_id
ON sales(product_id);

-- Index on sale_date for time-based queries
CREATE INDEX IF NOT EXISTS idx_sales_sale_date
ON sales(sale_date);