CREATE DATABASE IF NOT EXISTS dwh;

USE dwh;

-- Dimensions

CREATE TABLE IF NOT EXISTS dwh.dim_user
(
    id              Int64,
    username        String,
    email           String,
    phone_number    String,
    is_verified     UInt8,
    bank_account    String,
    rating          Float32,
    password_hash   String,
    created_at      DateTime64(3, 'UTC'),
    wallet          String
)
ENGINE = MergeTree ORDER BY (id);

CREATE TABLE IF NOT EXISTS dwh.dim_product
(
    id Int64,
    title String,
    description String,
    brand LowCardinality(String),
    manufacturer_sku String
)
ENGINE = MergeTree ORDER BY (brand, id);

CREATE TABLE IF NOT EXISTS dwh.dim_seller
(
    id Int64,
    user_id Int64,
    seller_name String,
    legal_name String,
    registered_address String,
    registration_number String,
    registration_country LowCardinality(String),
    verification_status LowCardinality(String),
    rating Float32
)
ENGINE = MergeTree ORDER BY (registration_country, verification_status, id);

CREATE TABLE IF NOT EXISTS dwh.dim_product_listing
(
    id Int64,
    product_id Int64,
    seller_id Int64,
    price Decimal(18, 2),
    seller_sku String,
    shown_status LowCardinality(String)
)
ENGINE = MergeTree ORDER BY (product_id, seller_id, id);

-- Facts

CREATE TABLE IF NOT EXISTS dwh.fact_order
(
    id Int64,
    user_id Int64,
    total_amount Decimal(18, 2),
    created_at DateTime64(3, 'UTC')
)
ENGINE = MergeTree ORDER BY (created_at, id);

CREATE TABLE IF NOT EXISTS dwh.fact_seller_order
(
    id Int64,
    order_id Int64,
    seller_id Int64,
    subtotal_amount Decimal(18, 2),
)
ENGINE = MergeTree ORDER BY (order_id, seller_id, id);

CREATE TABLE IF NOT EXISTS dwh.fact_order_item
(
    id Int64,
    seller_order_id Int64,
    listing_id Int64,
    quantity Int32,
    price_per_item Decimal(18, 2)
)
ENGINE = MergeTree ORDER BY (seller_order_id, listing_id, id);