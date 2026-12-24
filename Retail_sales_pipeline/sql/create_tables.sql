
-- Create the database if it does not exist
CREATE DATABASE IF NOT EXISTS retail_sales;

-- Select the database
USE retail_sales;


-- 1. CUSTOMER DIMENSION TABLE
-- Stores unique customer information

CREATE TABLE IF NOT EXISTS dim_customer (
    customer_key INT AUTO_INCREMENT PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL UNIQUE
);


-- 2. PRODUCT DIMENSION TABLE
-- Stores unique product information

CREATE TABLE IF NOT EXISTS dim_product (
    product_key INT AUTO_INCREMENT PRIMARY KEY,
    stock_code VARCHAR(50) NOT NULL UNIQUE,
    description VARCHAR(255)
);


-- 3. COUNTRY DIMENSION TABLE
-- Stores country and region information

CREATE TABLE IF NOT EXISTS dim_country (
    country_key INT AUTO_INCREMENT PRIMARY KEY,
    country_name VARCHAR(100) NOT NULL UNIQUE,
    region VARCHAR(100) NOT NULL
);


-- 4. DATE DIMENSION TABLE
-- Stores date, year, month and day information

CREATE TABLE IF NOT EXISTS dim_date (
    date_key INT AUTO_INCREMENT PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year INT NOT NULL,
    month INT NOT NULL,
    day INT NOT NULL
);


-- 5. FACT INVOICE LINE TABLE
-- Stores sales transactions and dimension references

CREATE TABLE IF NOT EXISTS fact_invoice_line (
    fact_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    -- Original row ID from raw staging table
    source_row_id BIGINT NOT NULL UNIQUE,

    -- Invoice information
    invoice VARCHAR(50) NOT NULL,

    -- Foreign keys to dimension tables
    customer_key INT,
    product_key INT,
    country_key INT,
    date_key INT,

    -- Transaction information
    quantity INT,
    price_gbp DECIMAL(15,4),
    gross_gbp DECIMAL(18,4),

    -- Currency conversion information
    fx_rate DECIMAL(15,8),
    rate_date DATE,
    gross_usd DECIMAL(18,4),

    -- Data cleaning flags
    is_cancelled BOOLEAN DEFAULT FALSE,
    is_stock_write_off BOOLEAN DEFAULT FALSE,
    is_non_product BOOLEAN DEFAULT FALSE,
    is_free_sample BOOLEAN DEFAULT FALSE,

    -- Foreign key constraints
    CONSTRAINT fk_fact_customer
        FOREIGN KEY (customer_key)
        REFERENCES dim_customer(customer_key),

    CONSTRAINT fk_fact_product
        FOREIGN KEY (product_key)
        REFERENCES dim_product(product_key),

    CONSTRAINT fk_fact_country
        FOREIGN KEY (country_key)
        REFERENCES dim_country(country_key),

    CONSTRAINT fk_fact_date
        FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key),

    -- Indexes for common queries
    INDEX idx_fact_invoice (invoice),
    INDEX idx_fact_date (date_key),
    INDEX idx_fact_customer (customer_key),
    INDEX idx_fact_product (product_key)
);


-- 6. DATA QUALITY ISSUE TABLE
-- Stores every rejected or corrected row and its reason

CREATE TABLE IF NOT EXISTS data_quality_issue (
    issue_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    -- Original row ID from raw staging table
    source_row_id BIGINT NOT NULL,

    -- Rule that identified the issue
    rule_code VARCHAR(10) NOT NULL,

    -- Explanation of the issue
    issue_description VARCHAR(500) NOT NULL,

    -- Action taken on the row
    action_taken VARCHAR(100) NOT NULL,

    -- Time when issue was recorded
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Indexes for searching issues
    INDEX idx_issue_source_row (source_row_id),
    INDEX idx_issue_rule (rule_code)
);
