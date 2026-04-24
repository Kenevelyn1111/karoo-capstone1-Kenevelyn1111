-- DDL for Karoo Agricultural Database

-- Drop tables if they exist to allow clean recreation
DROP TABLE IF EXISTS Harvest_Log;
DROP TABLE IF EXISTS Certifications;
DROP TABLE IF EXISTS Orders;
DROP TABLE IF EXISTS Sales_Targets;
DROP TABLE IF EXISTS Suppliers;

-- 1. Suppliers Table (Baseline)
CREATE TABLE Suppliers (
    supplier_id SERIAL PRIMARY KEY,
    farm_name VARCHAR(100) NOT NULL,
    region VARCHAR(50) NOT NULL,
    contact_email VARCHAR(100) UNIQUE
);

-- 2. Orders Table (Baseline)
CREATE TABLE Orders (
    order_id SERIAL PRIMARY KEY,
    supplier_id INT NOT NULL,
    order_date DATE NOT NULL,
    total_price DECIMAL(12,2) NOT NULL,
    status VARCHAR(50) NOT NULL,
    FOREIGN KEY (supplier_id) REFERENCES Suppliers(supplier_id) ON DELETE CASCADE
);

-- 3. Sales_Targets Table (New Extension)
CREATE TABLE Sales_Targets (
    region VARCHAR(50) NOT NULL,
    quarter VARCHAR(10) NOT NULL,
    target_amount DECIMAL(12,2) NOT NULL,
    PRIMARY KEY (region, quarter)
);

-- 4. Certifications Table (New Extension)
CREATE TABLE Certifications (
    cert_id SERIAL PRIMARY KEY,
    supplier_id INT NOT NULL,
    certification_name VARCHAR(100) NOT NULL,
    issue_date DATE NOT NULL,
    valid_until DATE NOT NULL,
    FOREIGN KEY (supplier_id) REFERENCES Suppliers(supplier_id) ON DELETE CASCADE,
    UNIQUE (supplier_id, certification_name)
);

-- 5. Harvest_Log Table (New Extension)
CREATE TABLE Harvest_Log (
    harvest_id SERIAL PRIMARY KEY,
    supplier_id INT NOT NULL,
    crop_type VARCHAR(100) NOT NULL,
    harvest_date DATE NOT NULL,
    yield_kg DECIMAL(10,2) NOT NULL,
    quality_grade VARCHAR(2) NOT NULL,
    FOREIGN KEY (supplier_id) REFERENCES Suppliers(supplier_id) ON DELETE CASCADE
);
