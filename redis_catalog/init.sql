CREATE TABLE IF NOT EXISTS products (id INT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(100) NOT NULL, category VARCHAR(100) NOT NULL, price DECIMAL(10,2) NOT NULL);
INSERT INTO products (name,category,price) VALUES ('Laptop','Electronics',45000),('Mouse','Accessories',499),('Keyboard','Accessories',999),('Notebook','Stationery',80),('Headphones','Electronics',1499);
