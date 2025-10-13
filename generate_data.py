"""
零售销售数据生成脚本
运行此脚本生成模拟的销售数据CSV文件
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# 设置随机种子以保证可复现
np.random.seed(42)
random.seed(42)

# 配置参数
NUM_RECORDS = 1000  # 生成1000条记录

# 定义产品类别和产品
categories = ['电子产品', '服装', '食品', '家居用品', '图书']
products = {
    '电子产品': ['手机', '笔记本电脑', '耳机', '充电器', '数据线'],
    '服装': ['T恤', '牛仔裤', '运动鞋', '外套', '连衣裙'],
    '食品': ['零食', '饮料', '水果', '速食', '调味品'],
    '家居用品': ['毛巾', '床单', '收纳盒', '餐具', '清洁用品'],
    '图书': ['小说', '技术书籍', '儿童读物', '杂志', '教材']
}

# 定义城市和分店
cities = ['北京', '上海', '广州', '深圳', '成都', '杭州']
branches = ['A店', 'B店', 'C店']

# 定义支付方式
payment_methods = ['支付宝', '微信支付', '信用卡', '现金']

# 生成日期范围（2023年全年）
start_date = datetime(2023, 1, 1)
end_date = datetime(2023, 12, 31)
date_range = (end_date - start_date).days

# 生成数据
data = []

for i in range(NUM_RECORDS):
    # 随机日期
    random_days = random.randint(0, date_range)
    order_date = start_date + timedelta(days=random_days)
    
    # 随机选择产品类别和产品
    category = random.choice(categories)
    product = random.choice(products[category])
    
    # 根据产品类别设置价格范围
    price_ranges = {
        '电子产品': (50, 5000),
        '服装': (30, 500),
        '食品': (5, 100),
        '家居用品': (10, 200),
        '图书': (15, 150)
    }
    min_price, max_price = price_ranges[category]
    unit_price = round(random.uniform(min_price, max_price), 2)
    
    # 随机数量（1-10件）
    quantity = random.randint(1, 10)
    
    # 计算总价
    total_price = round(unit_price * quantity, 2)
    
    # 成本（售价的60%-80%）
    cost_ratio = random.uniform(0.6, 0.8)
    cost = round(total_price * cost_ratio, 2)
    
    # 利润
    profit = round(total_price - cost, 2)
    
    # 随机选择城市、分店、支付方式
    city = random.choice(cities)
    branch = random.choice(branches)
    payment = random.choice(payment_methods)
    
    # 客户ID（模拟1000个不同客户）
    customer_id = f'C{random.randint(1001, 2000):04d}'
    
    # 订单ID
    order_id = f'ORD{i+1:06d}'
    
    # 添加到数据列表
    data.append({
        '订单ID': order_id,
        '日期': order_date.strftime('%Y-%m-%d'),
        '城市': city,
        '分店': branch,
        '产品类别': category,
        '产品名称': product,
        '单价': unit_price,
        '数量': quantity,
        '销售额': total_price,
        '成本': cost,
        '利润': profit,
        '支付方式': payment,
        '客户ID': customer_id
    })

# 创建DataFrame
df = pd.DataFrame(data)

# 随机添加一些缺失值（模拟真实数据问题）
missing_indices = np.random.choice(df.index, size=20, replace=False)
df.loc[missing_indices[:10], '支付方式'] = np.nan
df.loc[missing_indices[10:], '客户ID'] = np.nan

# 随机添加一些重复订单（模拟数据质量问题）
duplicate_rows = df.sample(n=15)
df = pd.concat([df, duplicate_rows], ignore_index=True)

# 打乱顺序
df = df.sample(frac=1).reset_index(drop=True)

# 保存为CSV文件
df.to_csv('sales_data.csv', index=False, encoding='utf-8-sig')

print(f"✅ 数据生成完成！")
print(f"📊 总记录数: {len(df)}")
print(f"📁 文件保存为: sales_data.csv")
print(f"\n数据预览:")
print(df.head())
print(f"\n数据信息:")
print(df.info())