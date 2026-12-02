CREATE TABLE IF NOT EXISTS app_category (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL UNIQUE,
    slug VARCHAR(140) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS app_product (
    id SERIAL PRIMARY KEY,
    category_id INTEGER NOT NULL REFERENCES app_category(id) ON DELETE CASCADE,
    name VARCHAR(200) NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    price NUMERIC(10, 2) NOT NULL,
    stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    image_url VARCHAR(200),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS app_order (
    id SERIAL PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL,
    customer_email VARCHAR(254) NOT NULL,
    total_amount NUMERIC(10, 2) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_product_category_id ON app_product(category_id);
CREATE INDEX IF NOT EXISTS idx_order_status ON app_order(status);

INSERT INTO app_category (name, slug) VALUES
    ('Electronics', 'electronics'),
    ('Accessories', 'accessories')
ON CONFLICT (slug) DO NOTHING;

INSERT INTO app_product (category_id, name, description, price, stock, image_url)
SELECT c.id, 'Smart Robot Vacuum', 'Autonomous cleaning robot for home and office', 299.99, 15, 'https://example.com/images/robot.jpg'
FROM app_category c WHERE c.slug = 'electronics'
AND NOT EXISTS (SELECT 1 FROM app_product WHERE name = 'Smart Robot Vacuum');

INSERT INTO app_product (category_id, name, description, price, stock, image_url)
SELECT c.id, 'USB-C Mechanical Keyboard', 'Tactile wireless mechanical keyboard', 89.50, 30, 'https://example.com/images/keyboard.jpg'
FROM app_category c WHERE c.slug = 'accessories'
AND NOT EXISTS (SELECT 1 FROM app_product WHERE name = 'USB-C Mechanical Keyboard');
