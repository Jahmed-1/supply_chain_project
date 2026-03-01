-- =============================================
-- Supply Chain Database Schema
-- Schema: sc
-- =============================================

CREATE SCHEMA IF NOT EXISTS sc;
SET search_path TO sc;

-- =========================
-- Suppliers Table
-- =========================
CREATE TABLE suppliers (
    supplier_id BIGSERIAL PRIMARY KEY,
    supplier_name VARCHAR(100) NOT NULL,
    contact_email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- Products Table
-- =========================
CREATE TABLE products (
    product_id BIGSERIAL PRIMARY KEY,
    sku VARCHAR(50) UNIQUE NOT NULL,
    product_name VARCHAR(150) NOT NULL,
    category VARCHAR(100),
    unit_cost NUMERIC(10,2) NOT NULL CHECK (unit_cost >= 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- Purchase Orders Table
-- =========================
CREATE TABLE purchase_orders (
    po_id BIGSERIAL PRIMARY KEY,
    supplier_id BIGINT NOT NULL 
        REFERENCES suppliers(supplier_id)
        ON DELETE CASCADE,
    order_date DATE NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- Sales Table
-- =========================
CREATE TABLE sales (
    sale_id BIGSERIAL PRIMARY KEY,
    product_id BIGINT NOT NULL 
        REFERENCES products(product_id)
        ON DELETE CASCADE,
    sale_date DATE NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10,2) NOT NULL CHECK (unit_price >= 0)
);