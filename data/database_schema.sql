-- 表: customers
-- 客户ID，主键，自增
  id int NOT NULL PRIMARY KEY -- 客户ID，主键，自增
  name varchar NOT NULL -- 客户姓名，不能为空
  email varchar UNIQUE -- 客户邮箱，唯一标识
  age int INDEX -- 客户年龄
  city varchar INDEX -- 客户所在城市
  created_at timestamp -- 客户注册时间，默认当前时间

-- 表: order_items
-- 订单项ID，主键，自增
  id int NOT NULL PRIMARY KEY -- 订单项ID，主键，自增
  order_id int INDEX -- 订单ID，外键关联orders表
  product_id int INDEX -- 产品ID，外键关联products表
  quantity int -- 购买数量
  unit_price decimal -- 单价
  subtotal decimal -- 小计金额

-- 表: orders
-- 订单ID，主键，自增
  id int NOT NULL PRIMARY KEY -- 订单ID，主键，自增
  customer_id int INDEX -- 客户ID，外键关联customers表
  order_date date INDEX -- 订单日期
  total_amount decimal -- 订单总金额，精确到分
  status varchar INDEX -- 订单状态（待付款、已付款、已发货、已完成、已取消等）

-- 表: products
-- 产品ID，主键，自增
  id int NOT NULL PRIMARY KEY -- 产品ID，主键，自增
  name varchar NOT NULL -- 产品名称，不能为空
  price decimal -- 产品价格，精确到分
  category varchar INDEX -- 产品分类（电子产品、服装、食品等）