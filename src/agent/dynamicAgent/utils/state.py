from typing import TypedDict

class Skill(TypedDict):  
    """A skill that can be progressively disclosed to the agent."""
    name: str  # Unique identifier for the skill
    description: str  # 1-2 sentence description to show in system prompt
    content: str  # Full skill content with detailed instructions



SKILLS: list[Skill] = [
    {
        "name": "sales_analytics",
        "description": "用于销售数据分析的数据库架构与业务逻辑，涵盖客户、订单与收入。",
        "content": """# 销售分析（Sales Analytics）架构

## 表结构（Tables）

### customers（客户）
- customer_id（PRIMARY KEY 主键）
- name（姓名）
- email（邮箱）
- signup_date（注册日期）
- status（状态：active/inactive）
- customer_tier（客户等级：bronze/silver/gold/platinum）

### orders（订单）
- order_id（PRIMARY KEY 主键）
- customer_id（FOREIGN KEY 外键 -> customers）
- order_date（下单日期）
- status（状态：pending/completed/cancelled/refunded）
- total_amount（订单总额）
- sales_region（销售区域：north/south/east/west）

### order_items（订单明细）
- item_id（PRIMARY KEY 主键）
- order_id（FOREIGN KEY 外键 -> orders）
- product_id（产品ID）
- quantity（数量）
- unit_price（单价）
- discount_percent（折扣百分比）

## 业务逻辑（Business Logic）

**活跃客户（Active customers）**：status = 'active' 且 signup_date <= CURRENT_DATE - INTERVAL '90 days'

**收入计算（Revenue calculation）**：仅统计 status = 'completed' 的订单；使用 orders.total_amount 字段（已包含折扣）。

**客户终身价值（CLV）**：某客户所有已完成订单金额之和。

**高价值订单（High-value orders）**：total_amount > 1000 的订单。

## 示例查询（Example Query）

-- 最近一个季度按收入排序的前10位客户
SELECT
    c.customer_id,
    c.name,
    c.customer_tier,
    SUM(o.total_amount) as total_revenue
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
WHERE o.status = 'completed'
  AND o.order_date >= CURRENT_DATE - INTERVAL '3 months'
GROUP BY c.customer_id, c.name, c.customer_tier
ORDER BY total_revenue DESC
LIMIT 10;
""",
    },
    {
        "name": "inventory_management",
        "description": "用于库存管理的数据库架构与业务逻辑，涵盖产品、仓库与库存水平。",
        "content": """# 库存管理（Inventory Management）架构

## 表结构（Tables）

### products（产品）
- product_id（PRIMARY KEY 主键）
- product_name（产品名称）
- sku（库存单位）
- category（品类）
- unit_cost（单位成本）
- reorder_point（补货点：低于该值需补货）
- discontinued（是否停产，boolean）

### warehouses（仓库）
- warehouse_id（PRIMARY KEY 主键）
- warehouse_name（仓库名称）
- location（位置）
- capacity（容量）

### inventory（库存）
- inventory_id（PRIMARY KEY 主键）
- product_id（FOREIGN KEY 外键 -> products）
- warehouse_id（FOREIGN KEY 外键 -> warehouses）
- quantity_on_hand（在库数量）
- last_updated（最后更新时间）

### stock_movements（库存变动）
- movement_id（PRIMARY KEY 主键）
- product_id（FOREIGN KEY 外键 -> products）
- warehouse_id（FOREIGN KEY 外键 -> warehouses）
- movement_type（类型：inbound/outbound/transfer/adjustment）
- quantity（数量：入库为正，出库为负）
- movement_date（变动日期）
- reference_number（参考编号）

## 业务逻辑（Business Logic）

**可用库存（Available stock）**：inventory.quantity_on_hand > 0 的记录。

**需要补货的产品（Products needing reorder）**：所有仓库的 quantity_on_hand 总和 <= products.reorder_point 的产品。

**仅统计活跃产品（Active products only）**：排除 discontinued = true 的产品（除非特定分析停产项）。

**库存估值（Stock valuation）**：quantity_on_hand * unit_cost。

## 示例查询（Example Query）

-- 跨所有仓库补货点以下的产品列表
SELECT
    p.product_id,
    p.product_name,
    p.reorder_point,
    SUM(i.quantity_on_hand) as total_stock,
    p.unit_cost,
    (p.reorder_point - SUM(i.quantity_on_hand)) as units_to_reorder
FROM products p
JOIN inventory i ON p.product_id = i.product_id
WHERE p.discontinued = false
GROUP BY p.product_id, p.product_name, p.reorder_point, p.unit_cost
HAVING SUM(i.quantity_on_hand) <= p.reorder_point
ORDER BY units_to_reorder DESC;
""",
    },
]
