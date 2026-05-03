"""
测试 merge 列名冲突问题
"""

import pandas as pd
import numpy as np

print("="*80)
print("测试 merge 列名冲突问题")
print("="*80)

# 创建模拟数据
data = pd.DataFrame({
    '客户ID': ['C001', 'C002', 'C003', 'C001', 'C002'],
    '订单ID': ['O001', 'O002', 'O003', 'O004', 'O005'],
    '销售额': [100, 200, 300, 150, 250],
    '客户层级': ['普通客户', '银卡客户', '金卡客户', '普通客户', '银卡客户']  # 已经有客户层级列
})

print("\n1. 原始数据 (已有客户层级列):")
print(data)

# 创建 customer_analysis
customer_analysis = data.groupby('客户ID').agg({
    '订单ID': 'count',
    '销售额': 'sum'
}).rename(columns={'订单ID': '购买次数', '销售额': '总消费金额'})

customer_analysis['客户层级'] = pd.cut(
    customer_analysis['总消费金额'],
    bins=[0, 200, 400, float('inf')],
    labels=['普通客户', '银卡客户', '金卡客户']
)

print("\n2. customer_analysis:")
print(customer_analysis)
print(f"\n   customer_analysis 索引: {customer_analysis.index.name}")
print(f"   customer_analysis 列: {customer_analysis.columns.tolist()}")

# 测试 merge
print("\n3. 测试 merge (两边都有客户层级列):")
try:
    merged = data.merge(
        customer_analysis[['客户层级']], 
        left_on='客户ID', 
        right_index=True
    )
    print(f"   merged 形状: {merged.shape}")
    print(f"   merged 列: {merged.columns.tolist()}")
    print(f"\n   merged 数据:")
    print(merged)
    
    # 尝试按客户层级分组
    if '客户层级' in merged.columns:
        print(f"\n   客户层级列存在！")
        result = merged.groupby('客户层级')['销售额'].sum()
        print(f"   分组结果: {result.tolist()}")
    else:
        print(f"\n   客户层级列不存在！")
        # 检查是否有带后缀的列
        for col in merged.columns:
            if '客户层级' in col:
                print(f"   找到列: {col}")
except Exception as e:
    print(f"   Merge 失败: {e}")
    import traceback
    traceback.print_exc()

# 测试修复后的方法
print("\n4. 测试修复后的方法 (使用 map):")
try:
    customer_totals = data.groupby('客户ID')['销售额'].sum()
    
    customer_levels = pd.cut(
        customer_totals,
        bins=[0, 200, 400, float('inf')],
        labels=['普通客户', '银卡客户', '金卡客户']
    )
    
    level_map = customer_levels.to_dict()
    
    data_with_level = data.copy()
    data_with_level['客户层级'] = data_with_level['客户ID'].map(level_map)
    
    print(f"   data_with_level 列: {data_with_level.columns.tolist()}")
    print(f"\n   data_with_level 数据:")
    print(data_with_level)
    
    level_sales = data_with_level.groupby('客户层级')['销售额'].sum()
    print(f"\n   分组结果: {level_sales.tolist()}")
except Exception as e:
    print(f"   修复后的方法失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*80)
print("测试完成!")
print("="*80)
