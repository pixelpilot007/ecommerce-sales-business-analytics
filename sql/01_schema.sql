CREATE DATABASE IF NOT EXISTS olist_bi;
USE olist_bi;

-- Import source-level clean CSVs into these tables. IDs are retained from Olist.
CREATE TABLE IF NOT EXISTS customers (
  customer_id VARCHAR(40) PRIMARY KEY,
  customer_unique_id VARCHAR(40),
  customer_zip_code_prefix INT,
  customer_city VARCHAR(120),
  customer_state CHAR(2)
);
CREATE TABLE IF NOT EXISTS sellers (
  seller_id VARCHAR(40) PRIMARY KEY,
  seller_zip_code_prefix INT,
  seller_city VARCHAR(120),
  seller_state CHAR(2)
);
CREATE TABLE IF NOT EXISTS products (
  product_id VARCHAR(40) PRIMARY KEY,
  product_category_name VARCHAR(120),
  product_name_lenght INT,
  product_description_lenght INT,
  product_photos_qty INT,
  product_weight_g INT,
  product_length_cm INT,
  product_height_cm INT,
  product_width_cm INT
);
CREATE TABLE IF NOT EXISTS orders (
  order_id VARCHAR(40) PRIMARY KEY,
  customer_id VARCHAR(40),
  order_status VARCHAR(30),
  order_purchase_timestamp DATETIME,
  order_approved_at DATETIME NULL,
  order_delivered_carrier_date DATETIME NULL,
  order_delivered_customer_date DATETIME NULL,
  order_estimated_delivery_date DATETIME NULL,
  CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
CREATE TABLE IF NOT EXISTS order_items (
  order_id VARCHAR(40),
  order_item_id INT,
  product_id VARCHAR(40),
  seller_id VARCHAR(40),
  shipping_limit_date DATETIME NULL,
  price DECIMAL(12,2),
  freight_value DECIMAL(12,2),
  PRIMARY KEY(order_id, order_item_id),
  FOREIGN KEY(order_id) REFERENCES orders(order_id),
  FOREIGN KEY(product_id) REFERENCES products(product_id),
  FOREIGN KEY(seller_id) REFERENCES sellers(seller_id)
);
CREATE TABLE IF NOT EXISTS payments (
  order_id VARCHAR(40),
  payment_sequential INT,
  payment_type VARCHAR(40),
  payment_installments INT,
  payment_value DECIMAL(12,2),
  PRIMARY KEY(order_id, payment_sequential),
  FOREIGN KEY(order_id) REFERENCES orders(order_id)
);
CREATE TABLE IF NOT EXISTS reviews (
  review_id VARCHAR(40),
  order_id VARCHAR(40),
  review_score INT,
  review_comment_title TEXT,
  review_comment_message TEXT,
  review_creation_date DATETIME NULL,
  review_answer_timestamp DATETIME NULL,
  PRIMARY KEY(review_id, order_id),
  FOREIGN KEY(order_id) REFERENCES orders(order_id)
);
CREATE TABLE IF NOT EXISTS category_translation (
  product_category_name VARCHAR(120) PRIMARY KEY,
  product_category_name_english VARCHAR(120)
);
CREATE INDEX idx_orders_purchase ON orders(order_purchase_timestamp);
CREATE INDEX idx_orders_status ON orders(order_status);
CREATE INDEX idx_items_product ON order_items(product_id);
CREATE INDEX idx_items_seller ON order_items(seller_id);
