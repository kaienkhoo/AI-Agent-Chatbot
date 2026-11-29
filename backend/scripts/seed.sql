INSERT INTO products (id, name, price, stock)
VALUES
    (101, 'Wireless Mouse', 49.90, 10),
    (102, 'Wireless Headphone', 99.90, 10),
    (103, 'Wireless Keyboard', 149.90, 10)
ON CONFLICT (id) DO NOTHING;

INSERT INTO orders (id, product_id, quantity, status)
VALUES
    (5001, 102, 1, 'delivered'),
    (5002, 101, 2, 'processing')
ON CONFLICT (id) DO NOTHING;