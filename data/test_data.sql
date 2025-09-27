-- Vanna测试数据SQL脚本
-- 用于导入示例数据到MySQL数据库

-- 设置字符集
SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS vanna_test CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE vanna_test;

-- 删除已存在的表（如果存在）
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

-- 创建客户表
CREATE TABLE customers (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '客户ID，主键，自增',
    name VARCHAR(100) NOT NULL COMMENT '客户姓名，不能为空',
    email VARCHAR(100) UNIQUE COMMENT '客户邮箱，唯一标识',
    age INT COMMENT '客户年龄',
    city VARCHAR(50) COMMENT '客户所在城市',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '客户注册时间，默认当前时间'
) COMMENT '客户信息表，存储所有客户的基本信息';

-- 创建产品表
CREATE TABLE products (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '产品ID，主键，自增',
    name VARCHAR(100) NOT NULL COMMENT '产品名称，不能为空',
    price DECIMAL(10,2) COMMENT '产品价格，精确到分',
    category VARCHAR(50) COMMENT '产品分类（电子产品、服装、食品等）'
) COMMENT '产品信息表，存储所有产品的详细信息';

-- 创建订单表
CREATE TABLE orders (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '订单ID，主键，自增',
    customer_id INT COMMENT '客户ID，外键关联customers表',
    order_date DATE COMMENT '订单日期',
    total_amount DECIMAL(10,2) COMMENT '订单总金额，精确到分',
    status VARCHAR(20) COMMENT '订单状态（待付款、已付款、已发货、已完成、已取消等）',
    FOREIGN KEY (customer_id) REFERENCES customers(id)
) COMMENT '订单信息表，存储所有订单的详细信息';

-- 创建订单明细表
CREATE TABLE order_items (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '订单项ID，主键，自增',
    order_id INT COMMENT '订单ID，外键关联orders表',
    product_id INT COMMENT '产品ID，外键关联products表',
    quantity INT COMMENT '购买数量',
    unit_price DECIMAL(10,2) COMMENT '单价',
    subtotal DECIMAL(10,2) COMMENT '小计金额',
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
) COMMENT '订单明细表，存储每个订单中的具体产品信息';

-- 插入客户测试数据
INSERT INTO customers (name, email, age, city, created_at) VALUES
('张三', 'zhangsan@email.com', 28, '北京', '2024-01-15 10:30:00'),
('李四', 'lisi@email.com', 35, '上海', '2024-01-16 14:20:00'),
('王五', 'wangwu@email.com', 42, '广州', '2024-01-17 09:15:00'),
('赵六', 'zhaoliu@email.com', 31, '深圳', '2024-01-18 16:45:00'),
('钱七', 'qianqi@email.com', 26, '北京', '2024-01-19 11:30:00'),
('孙八', 'sunba@email.com', 38, '上海', '2024-01-20 13:20:00'),
('周九', 'zhoujiu@email.com', 29, '杭州', '2024-01-21 15:10:00'),
('吴十', 'wushi@email.com', 33, '成都', '2024-01-22 08:45:00'),
('郑十一', 'zhengshiyi@email.com', 27, '武汉', '2024-01-23 12:30:00'),
('王十二', 'wangshier@email.com', 45, '西安', '2024-01-24 17:20:00');

-- 插入产品测试数据
INSERT INTO products (name, price, category) VALUES
('iPhone 15 Pro', 7999.00, '电子产品'),
('MacBook Air M2', 8999.00, '电子产品'),
('AirPods Pro', 1999.00, '电子产品'),
('Nike运动鞋', 599.00, '服装'),
('优衣库T恤', 99.00, '服装'),
('Zara外套', 299.00, '服装'),
('有机苹果', 15.80, '食品'),
('进口牛奶', 25.60, '食品'),
('有机大米', 45.00, '食品'),
('咖啡豆', 88.00, '食品'),
('沙发', 2999.00, '家居用品'),
('台灯', 199.00, '家居用品'),
('Python编程书', 89.00, '图书'),
('数据结构与算法', 79.00, '图书'),
('机器学习实战', 99.00, '图书');

-- 插入订单测试数据
INSERT INTO orders (customer_id, order_date, total_amount, status) VALUES
(1, '2024-01-25', 7999.00, '已完成'),
(2, '2024-01-26', 8999.00, '已完成'),
(3, '2024-01-27', 1999.00, '已发货'),
(4, '2024-01-28', 898.00, '已付款'),
(5, '2024-01-29', 86.40, '已完成'),
(6, '2024-01-30', 2999.00, '待付款'),
(7, '2024-01-31', 267.00, '已完成'),
(8, '2024-02-01', 1999.00, '已发货'),
(9, '2024-02-02', 199.00, '已完成'),
(10, '2024-02-03', 89.00, '已完成'),
(1, '2024-02-04', 599.00, '已完成'),
(2, '2024-02-05', 99.00, '已完成'),
(3, '2024-02-06', 299.00, '已发货'),
(4, '2024-02-07', 15.80, '已完成'),
(5, '2024-02-08', 25.60, '已完成'),
(6, '2024-02-09', 45.00, '已完成'),
(7, '2024-02-10', 88.00, '已完成'),
(8, '2024-02-11', 2999.00, '待付款'),
(9, '2024-02-12', 199.00, '已完成'),
(10, '2024-02-13', 89.00, '已完成');

-- 插入订单明细测试数据
INSERT INTO order_items (order_id, product_id, quantity, unit_price, subtotal) VALUES
-- 订单1：张三购买iPhone 15 Pro
(1, 1, 1, 7999.00, 7999.00),
-- 订单2：李四购买MacBook Air M2
(2, 2, 1, 8999.00, 8999.00),
-- 订单3：王五购买AirPods Pro
(3, 3, 1, 1999.00, 1999.00),
-- 订单4：赵六购买Nike运动鞋和优衣库T恤
(4, 4, 1, 599.00, 599.00),
(4, 5, 3, 99.00, 297.00),
-- 订单5：钱七购买有机苹果和进口牛奶
(5, 7, 2, 15.80, 31.60),
(5, 8, 2, 25.60, 51.20),
-- 订单6：孙八购买沙发
(6, 11, 1, 2999.00, 2999.00),
-- 订单7：周九购买台灯和Python编程书
(7, 12, 1, 199.00, 199.00),
(7, 13, 1, 89.00, 89.00),
-- 订单8：吴十购买AirPods Pro
(8, 3, 1, 1999.00, 1999.00),
-- 订单9：郑十一购买台灯
(9, 12, 1, 199.00, 199.00),
-- 订单10：王十二购买Python编程书
(10, 13, 1, 89.00, 89.00),
-- 订单11：张三购买Nike运动鞋
(11, 4, 1, 599.00, 599.00),
-- 订单12：李四购买优衣库T恤
(12, 5, 1, 99.00, 99.00),
-- 订单13：王五购买Zara外套
(13, 6, 1, 299.00, 299.00),
-- 订单14：赵六购买有机苹果
(14, 7, 1, 15.80, 15.80),
-- 订单15：钱七购买进口牛奶
(15, 8, 1, 25.60, 25.60),
-- 订单16：孙八购买有机大米
(16, 9, 1, 45.00, 45.00),
-- 订单17：周九购买咖啡豆
(17, 10, 1, 88.00, 88.00),
-- 订单18：吴十购买沙发
(18, 11, 1, 2999.00, 2999.00),
-- 订单19：郑十一购买台灯
(19, 12, 1, 199.00, 199.00),
-- 订单20：王十二购买数据结构与算法书
(20, 14, 1, 79.00, 79.00);

-- 创建索引以提高查询性能
CREATE INDEX idx_customers_city ON customers(city);
CREATE INDEX idx_customers_age ON customers(age);
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_order_date ON orders(order_date);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_order_items_order_id ON order_items(order_id);
CREATE INDEX idx_order_items_product_id ON order_items(product_id);

-- 恢复外键检查
SET FOREIGN_KEY_CHECKS = 1;

-- 显示数据统计信息
SELECT 'customers' as table_name, COUNT(*) as record_count FROM customers
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'orders', COUNT(*) FROM orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items;

-- 显示一些示例查询结果
SELECT '=== 客户信息示例 ===' as info;
SELECT * FROM customers LIMIT 5;

SELECT '=== 产品信息示例 ===' as info;
SELECT * FROM products LIMIT 5;

SELECT '=== 订单信息示例 ===' as info;
SELECT o.id, c.name as customer_name, o.order_date, o.total_amount, o.status 
FROM orders o 
JOIN customers c ON o.customer_id = c.id 
LIMIT 5;

SELECT '=== 订单明细示例 ===' as info;
SELECT oi.order_id, p.name as product_name, oi.quantity, oi.unit_price, oi.subtotal
FROM order_items oi
JOIN products p ON oi.product_id = p.id
LIMIT 5;

-- 完成提示
SELECT '=== 测试数据导入完成 ===' as status;
SELECT '数据库: vanna_test' as database_name;
SELECT '表数量: 4' as table_count;
SELECT '总记录数: 65' as total_records;
