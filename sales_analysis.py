"""
零售销售数据分析脚本 - Cursor版本
可以直接在Cursor终端中运行
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
import os

warnings.filterwarnings('ignore')

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

print("="*80)
print("开始数据分析...")
print("="*80)

# ==================== 1. 数据加载 ====================
print("\n📊 步骤1: 加载数据")
df = pd.read_csv('sales_data.csv')
print(f"✅ 数据加载成功！数据形状: {df.shape}")
print("\n前5行数据预览:")
print(df.head())

# ==================== 2. 数据预处理 ====================
print("\n" + "="*80)
print("🔧 步骤2: 数据预处理")
print("="*80)

original_count = len(df)
print(f"\n原始数据量: {original_count} 条")

# 处理重复值
duplicates_count = df.duplicated().sum()
print(f"重复记录数: {duplicates_count} 条")
df = df.drop_duplicates()
print(f"删除重复后: {len(df)} 条")

# 处理缺失值
print(f"\n缺失值处理:")
missing_before = df.isnull().sum().sum()
print(f"处理前缺失值总数: {missing_before}")

df['支付方式'].fillna(df['支付方式'].mode()[0], inplace=True)
df = df.dropna(subset=['客户ID'])

print(f"处理后缺失值总数: {df.isnull().sum().sum()}")
print(f"最终数据量: {len(df)} 条")

# 数据类型转换
df['日期'] = pd.to_datetime(df['日期'])

# 特征工程
df['年份'] = df['日期'].dt.year
df['月份'] = df['日期'].dt.month
df['季度'] = df['日期'].dt.quarter
df['星期几'] = df['日期'].dt.dayofweek
df['是否周末'] = df['星期几'].isin([5, 6]).astype(int)
df['利润率'] = (df['利润'] / df['销售额'] * 100).round(2)

print("\n✅ 特征工程完成: 新增年份、月份、季度、星期几、是否周末、利润率")

# 保存清洗后的数据
df.to_csv('cleaned_sales_data.csv', index=False, encoding='utf-8-sig')
print("💾 清洗后的数据已保存: cleaned_sales_data.csv")

# ==================== 3. 数据分析 ====================
print("\n" + "="*80)
print("📈 步骤3: 数据分析")
print("="*80)

# 3.1 整体概况
print("\n【整体销售概况】")
total_sales = df['销售额'].sum()
total_profit = df['利润'].sum()
total_orders = len(df)
avg_order_value = df['销售额'].mean()
avg_profit_margin = df['利润率'].mean()

print(f"总销售额: ¥{total_sales:,.2f}")
print(f"总利润: ¥{total_profit:,.2f}")
print(f"订单总数: {total_orders:,} 笔")
print(f"平均订单金额: ¥{avg_order_value:,.2f}")
print(f"平均利润率: {avg_profit_margin:.2f}%")

# 3.2 时间趋势
print("\n【月度销售趋势】")
monthly_sales = df.groupby('月份').agg({
    '销售额': 'sum',
    '利润': 'sum',
    '订单ID': 'count'
}).rename(columns={'订单ID': '订单数'})
print(monthly_sales)

# 3.3 产品分析
print("\n【产品类别销售分析】")
category_sales = df.groupby('产品类别').agg({
    '销售额': 'sum',
    '利润': 'sum',
    '订单ID': 'count',
    '利润率': 'mean'
}).rename(columns={'订单ID': '订单数'}).sort_values('销售额', ascending=False)
print(category_sales)

print("\n【TOP10热销产品】")
top_products = df.groupby('产品名称').agg({
    '销售额': 'sum',
    '数量': 'sum',
    '订单ID': 'count'
}).rename(columns={'订单ID': '订单数'}).sort_values('销售额', ascending=False).head(10)
print(top_products)

# 3.4 地区分析
print("\n【城市销售排名】")
city_sales = df.groupby('城市').agg({
    '销售额': 'sum',
    '利润': 'sum',
    '订单ID': 'count'
}).rename(columns={'订单ID': '订单数'}).sort_values('销售额', ascending=False)
print(city_sales)

# 3.5 客户分析
print("\n【客户分析】")
customer_analysis = df.groupby('客户ID').agg({
    '订单ID': 'count',
    '销售额': 'sum',
    '利润': 'sum'
}).rename(columns={'订单ID': '购买次数', '销售额': '总消费金额'})

customer_analysis['平均订单金额'] = customer_analysis['总消费金额'] / customer_analysis['购买次数']
customer_analysis['客户等级'] = pd.cut(
    customer_analysis['总消费金额'],
    bins=[0, 1000, 3000, 10000, float('inf')],
    labels=['普通客户', '银卡客户', '金卡客户', 'VIP客户']
)

print("客户分层统计:")
print(customer_analysis['客户等级'].value_counts())

# ==================== 4. 数据可视化 ====================
print("\n" + "="*80)
print("🎨 步骤4: 生成可视化图表")
print("="*80)

# 创建输出文件夹
if not os.path.exists('visualizations'):
    os.makedirs('visualizations')
    print("✅ 创建visualizations文件夹")

# 图表1: 月度销售趋势
print("\n生成图表1: 月度销售趋势...")
fig, axes = plt.subplots(2, 1, figsize=(14, 10))

axes[0].plot(monthly_sales.index, monthly_sales['销售额'], 
             marker='o', linewidth=2, markersize=8, color='#2E86AB')
axes[0].fill_between(monthly_sales.index, monthly_sales['销售额'], alpha=0.3, color='#2E86AB')
axes[0].set_title('2023年月度销售额趋势', fontsize=16, fontweight='bold', pad=20)
axes[0].set_xlabel('月份', fontsize=12)
axes[0].set_ylabel('销售额 (¥)', fontsize=12)
axes[0].grid(True, alpha=0.3)
axes[0].set_xticks(range(1, 13))

axes[1].bar(monthly_sales.index, monthly_sales['订单数'], 
            color='#A23B72', alpha=0.7, edgecolor='black')
axes[1].set_title('2023年月度订单数趋势', fontsize=16, fontweight='bold', pad=20)
axes[1].set_xlabel('月份', fontsize=12)
axes[1].set_ylabel('订单数', fontsize=12)
axes[1].grid(True, alpha=0.3, axis='y')
axes[1].set_xticks(range(1, 13))

plt.tight_layout()
plt.savefig('visualizations/月度销售趋势.png', dpi=300, bbox_inches='tight')
plt.close()
print("✅ 已保存: visualizations/月度销售趋势.png")

# 图表2: 产品类别分析
print("生成图表2: 产品类别分析...")
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']
explode = [0.05 if i == 0 else 0 for i in range(len(category_sales))]

axes[0].pie(category_sales['销售额'], labels=category_sales.index, autopct='%1.1f%%',
            startangle=90, colors=colors, explode=explode, shadow=True)
axes[0].set_title('产品类别销售额占比', fontsize=16, fontweight='bold')

category_sales_sorted = category_sales.sort_values('销售额', ascending=True)
axes[1].barh(category_sales_sorted.index, category_sales_sorted['销售额'], 
             color=colors, edgecolor='black', alpha=0.8)
axes[1].set_title('各产品类别销售额对比', fontsize=16, fontweight='bold')
axes[1].set_xlabel('销售额 (¥)', fontsize=12)
axes[1].grid(True, alpha=0.3, axis='x')

plt.tight_layout()
plt.savefig('visualizations/产品类别分析.png', dpi=300, bbox_inches='tight')
plt.close()
print("✅ 已保存: visualizations/产品类别分析.png")

# 图表3: TOP10热销产品
print("生成图表3: TOP10热销产品...")
plt.figure(figsize=(14, 8))

top_products_sorted = top_products.sort_values('销售额', ascending=True)
plt.barh(range(len(top_products_sorted)), top_products_sorted['销售额'],
         color=plt.cm.viridis(np.linspace(0.3, 0.9, len(top_products_sorted))),
         edgecolor='black', alpha=0.85)

plt.yticks(range(len(top_products_sorted)), top_products_sorted.index)
plt.xlabel('销售额 (¥)', fontsize=12, fontweight='bold')
plt.title('TOP10热销产品排行', fontsize=16, fontweight='bold', pad=20)
plt.grid(True, alpha=0.3, axis='x')

plt.tight_layout()
plt.savefig('visualizations/TOP10热销产品.png', dpi=300, bbox_inches='tight')
plt.close()
print("✅ 已保存: visualizations/TOP10热销产品.png")

# 图表4: 城市业绩对比
print("生成图表4: 城市业绩对比...")
fig, ax = plt.subplots(figsize=(12, 6))

city_sales_sorted = city_sales.sort_values('销售额', ascending=False)
bars = ax.bar(range(len(city_sales_sorted)), city_sales_sorted['销售额'],
              color='#FF6B6B', alpha=0.7, edgecolor='black')
ax.set_xticks(range(len(city_sales_sorted)))
ax.set_xticklabels(city_sales_sorted.index)
ax.set_title('各城市销售额对比', fontsize=16, fontweight='bold', pad=20)
ax.set_ylabel('销售额 (¥)', fontsize=12)
ax.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('visualizations/城市业绩对比.png', dpi=300, bbox_inches='tight')
plt.close()
print("✅ 已保存: visualizations/城市业绩对比.png")

# 图表5: 客户分层分析
print("生成图表5: 客户分层分析...")
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

customer_level_counts = customer_analysis['客户等级'].value_counts()
colors_customer = ['#FFD93D', '#6BCB77', '#4D96FF', '#FF6B9D']

axes[0].pie(customer_level_counts.values, labels=customer_level_counts.index, 
            autopct='%1.1f%%', startangle=90, colors=colors_customer, shadow=True)
axes[0].set_title('客户等级分布', fontsize=16, fontweight='bold')

customer_level_sales = df.merge(customer_analysis[['客户等级']], 
                                left_on='客户ID', right_index=True)
level_contribution = customer_level_sales.groupby('客户等级')['销售额'].sum().sort_values(ascending=False)

axes[1].bar(range(len(level_contribution)), level_contribution.values,
            color=colors_customer, alpha=0.8, edgecolor='black')
axes[1].set_xticks(range(len(level_contribution)))
axes[1].set_xticklabels(level_contribution.index)
axes[1].set_title('各等级客户销售额贡献', fontsize=16, fontweight='bold')
axes[1].set_ylabel('销售额 (¥)', fontsize=12)
axes[1].grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('visualizations/客户分层分析.png', dpi=300, bbox_inches='tight')
plt.close()
print("✅ 已保存: visualizations/客户分层分析.png")

# 图表6: 相关性热力图
print("生成图表6: 相关性热力图...")
plt.figure(figsize=(10, 8))

correlation_vars = ['单价', '数量', '销售额', '成本', '利润', '利润率']
correlation_matrix = df[correlation_vars].corr()

sns.heatmap(correlation_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
            center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8})

plt.title('变量相关性分析热力图', fontsize=16, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig('visualizations/相关性热力图.png', dpi=300, bbox_inches='tight')
plt.close()
print("✅ 已保存: visualizations/相关性热力图.png")

# ==================== 5. 关键发现总结 ====================
print("\n" + "="*80)
print("📊 步骤5: 关键发现总结")
print("="*80)

best_month = monthly_sales['销售额'].idxmax()
best_quarter = df.groupby('季度')['销售额'].sum().idxmax()
top_category = category_sales.index[0]
top_city = city_sales.index[0]

print("\n🔍 核心洞察:")
print(f"   ✓ 销售高峰月份: {best_month}月")
print(f"   ✓ 最佳季度: 第{best_quarter}季度")
print(f"   ✓ 最畅销类别: {top_category}")
print(f"   ✓ 销售冠军城市: {top_city}")
print(f"   ✓ VIP客户数量: {(customer_analysis['客户等级'] == 'VIP客户').sum()}位")

print("\n" + "="*80)
print("🎉 分析完成！所有文件已生成")
print("="*80)
print("\n生成的文件:")
print("   📄 cleaned_sales_data.csv - 清洗后的数据")
print("   📁 visualizations/ - 包含6张可视化图表")
print("\n可以在Cursor中查看生成的图片！")
print("="*80)