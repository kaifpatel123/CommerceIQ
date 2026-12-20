-- CommerceIQ normalized transaction schema.
-- Create the database separately: createdb -U postgres commerceiq
-- Then apply this file: psql -U postgres -d commerceiq -f sql/schema.sql

BEGIN;

CREATE TABLE IF NOT EXISTS customers (
    customer_id BIGINT PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS countries (
    country_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    country_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS products (
    stockcode VARCHAR(50) PRIMARY KEY,
    description TEXT
);

CREATE TABLE IF NOT EXISTS invoices (
    invoice_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    invoice_number VARCHAR(50) NOT NULL UNIQUE,
    invoice_date TIMESTAMP NOT NULL,
    customer_id BIGINT NULL REFERENCES customers(customer_id),
    country_id BIGINT NOT NULL REFERENCES countries(country_id)
);

CREATE TABLE IF NOT EXISTS invoice_items (
    item_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    invoice_id BIGINT NOT NULL REFERENCES invoices(invoice_id),
    stockcode VARCHAR(50) NOT NULL REFERENCES products(stockcode),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(12, 3) NOT NULL CHECK (unit_price > 0),
    revenue NUMERIC(14, 3) NOT NULL CHECK (revenue > 0),
    source_row_number BIGINT NOT NULL UNIQUE CHECK (source_row_number > 0),
    source_invoiced_at TIMESTAMP NOT NULL,
    source_description TEXT,
    CONSTRAINT invoice_items_revenue_matches_quantity_price
        CHECK (revenue = quantity * unit_price)
);

CREATE INDEX IF NOT EXISTS idx_invoices_customer_id
    ON invoices(customer_id);
CREATE INDEX IF NOT EXISTS idx_invoices_country_id
    ON invoices(country_id);
CREATE INDEX IF NOT EXISTS idx_invoices_invoice_date
    ON invoices(invoice_date);
CREATE INDEX IF NOT EXISTS idx_invoice_items_invoice_id
    ON invoice_items(invoice_id);
CREATE INDEX IF NOT EXISTS idx_invoice_items_stockcode
    ON invoice_items(stockcode);
CREATE INDEX IF NOT EXISTS idx_invoice_items_source_invoiced_at
    ON invoice_items(source_invoiced_at);

COMMENT ON TABLE invoice_items IS
    'One row per source CSV row; exact duplicate transaction rows are retained.';
COMMENT ON COLUMN invoice_items.source_row_number IS
    'One-based row number in the source CSV; provides deterministic idempotency without collapsing legitimate duplicate lines.';
COMMENT ON COLUMN invoice_items.source_invoiced_at IS
    'Original row-level timestamp. Some invoice numbers have multiple timestamps on the same calendar day.';
COMMENT ON COLUMN invoice_items.source_description IS
    'Original row description retained when a stock code has multiple source descriptions.';
COMMENT ON COLUMN products.description IS
    'Canonical most-frequent non-empty source description for the stock code.';
COMMENT ON COLUMN invoices.invoice_date IS
    'Earliest source timestamp for this invoice; exact line timestamps are retained in invoice_items.';
COMMENT ON COLUMN invoice_items.unit_price IS
    'Three decimal places preserve all source unit prices, including 0.001 values.';

COMMIT;
