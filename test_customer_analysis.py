"""
测试客户层级分析函数
"""

import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

import pandas as pd

print("="*80)
print("测试客户层级分析函数")
print("="*80)

DATA_FILE = os.path.join(BASE_DIR, 'cleaned_sales_data.csv')

print(f"\n1. 加载数据: {DATA_FILE}")
df = pd.read_csv(DATA_FILE)
print(f"   数据形状: {df.shape}")
print(f"   列名: {df.columns.tolist()}")

print("\n2. 转换日期列...")
df['日期'] = pd.to_datetime(df['日期'])
print(f"   日期转换成功")

print("\n3. 测试修复后的 get_customer_level_analysis 函数...")

def get_customer_level_analysis_fixed(data: pd.DataFrame) -> dict:
    if data.empty:
        return {'levels': [], 'counts': [], 'sales': []}
    
    customer_totals = data.groupby('客户ID')['销售额'].sum()
    
    customer_levels = pd.cut(
        customer_totals,
        bins=[0, 1000, 3000, 10000, float('inf')],
        labels=['普通客户', '银卡客户', '金卡客户', 'VIP客户']
    )
    
    level_counts = customer_levels.value_counts()
    
    level_map = customer_levels.to_dict()
    
    data_with_level = data.copy()
    data_with_level['客户层级'] = data_with_level['客户ID'].map(level_map)
    
    level_sales = data_with_level.groupby('客户层级')['销售额'].sum()
    
    return {
        'levels': level_counts.index.tolist(),
        'counts': level_counts.values.tolist(),
        'sales': level_sales.values.tolist()
    }

result = get_customer_level_analysis_fixed(df)

print(f"\n   结果:")
print(f"   - 层级: {result['levels']}")
print(f"   - 客户数: {result['counts']}")
print(f"   - 销售额: {[f'{s:,.2f}' for s in result['sales']]}")

print("\n4. 测试原始函数（看看是否有问题）...")

def get_customer_level_analysis_original(data: pd.DataFrame) -> dict:
    if data.empty:
        return {'levels': [], 'counts': [], 'sales': []}
    
    customer_analysis = data.groupby('客户ID').agg({
        '订单ID': 'count',
        '销售额': 'sum'
    }).rename(columns={'订单ID': '购买次数', '销售额': '总消费金额'})
    
    customer_analysis['客户层级'] = pd.cut(
        customer_analysis['总消费金额'],
        bins=[0, 1000, 3000, 10000, float('inf')],
        labels=['普通客户', '银卡客户', '金卡客户', 'VIP客户']
    )
    
    level_counts = customer_analysis['客户层级'].value_counts()
    
    print(f"\n   customer_analysis 索引: {customer_analysis.index.name}")
    print(f"   customer_analysis 形状: {customer_analysis.shape}")
    print(f"   customer_analysis 列: {customer_analysis.columns.tolist()}")
    print(f"\n   data 形状: {data.shape}")
    print(f"   data 列: {data.columns.tolist()}")
    
    print(f"\n   尝试 merge...")
    try:
        merged = data.merge(
            customer_analysis[['客户层级']], 
            left_on='客户ID', 
            right_index=True
        )
        print(f"   merged 形状: {merged.shape}")
        print(f"   merged 列: {merged.columns.tolist()}")
        
        if '客户层级' in merged.columns:
            print(f"   客户层级列存在！")
            level_sales = merged.groupby('客户层级')['销售额'].sum()
            print(f"   level_sales: {level_sales.tolist()}")
        else:
            print(f"   客户层级列不存在！")
    except Exception as e:
        print(f"   Merge 失败: {e}")
        import traceback
        traceback.print_exc()
    
    return {
        'levels': level_counts.index.tolist(),
        'counts': level_counts.values.tolist(),
        'sales': []
    }

try:
    result_original = get_customer_level_analysis_original(df)
    print(f"\n   原始函数结果:")
    print(f"   - 层级: {result_original['levels']}")
    print(f"   - 客户数: {result_original['counts']}")
except Exception as e:
    print(f"\n   原始函数失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*80)
print("测试完成!")
print("="*80)
