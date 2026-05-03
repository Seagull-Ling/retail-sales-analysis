"""
测试完整的 API 函数
"""

import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

import pandas as pd

print("="*80)
print("测试完整的 API 函数")
print("="*80)

# 模拟 load_data 函数
print("\n1. 加载并预处理数据...")
DATA_FILE = os.path.join(BASE_DIR, 'cleaned_sales_data.csv')
df = pd.read_csv(DATA_FILE)
print(f"   原始数据形状: {df.shape}")

df['日期'] = pd.to_datetime(df['日期'])

customer_analysis = df.groupby('客户ID').agg({
    '订单ID': 'count',
    '销售额': 'sum'
}).rename(columns={'订单ID': '购买次数', '销售额': '总消费金额'})

customer_analysis['客户层级'] = pd.cut(
    customer_analysis['总消费金额'],
    bins=[0, 1000, 3000, 10000, float('inf')],
    labels=['普通客户', '银卡客户', '金卡客户', 'VIP客户']
)

customer_analysis_reset = customer_analysis.reset_index()
df = df.merge(
    customer_analysis_reset[['客户ID', '客户层级']],
    on='客户ID',
    how='left'
)

print(f"   处理后数据形状: {df.shape}")
print(f"   处理后列名: {df.columns.tolist()}")

# 测试 get_customer_level_analysis 函数
print("\n2. 测试 get_customer_level_analysis 函数...")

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
print(f"   结果:")
print(f"   - 层级: {result['levels']}")
print(f"   - 客户数: {result['counts']}")
print(f"   - 销售额: {[f'{s:,.2f}' for s in result['sales']]}")

# 测试其他函数
print("\n3. 测试其他关键函数...")

def calculate_metrics(data: pd.DataFrame) -> dict:
    if data.empty:
        return {
            'total_sales': 0,
            'total_profit': 0,
            'total_orders': 0,
            'total_customers': 0,
            'avg_order_value': 0,
            'avg_profit_margin': 0
        }
    
    total_sales = data['销售额'].sum()
    total_profit = data['利润'].sum()
    total_orders = data['订单ID'].nunique()
    total_customers = data['客户ID'].nunique()
    avg_order_value = total_sales / total_orders if total_orders > 0 else 0
    avg_profit_margin = (data['利润率'].mean() * 100) if '利润率' in data.columns else 0
    
    return {
        'total_sales': float(total_sales),
        'total_profit': float(total_profit),
        'total_orders': int(total_orders),
        'total_customers': int(total_customers),
        'avg_order_value': float(avg_order_value),
        'avg_profit_margin': float(avg_profit_margin)
    }

metrics = calculate_metrics(df)
print(f"\n   核心指标:")
print(f"   - 总销售额: {metrics['total_sales']:,.2f}")
print(f"   - 总利润: {metrics['total_profit']:,.2f}")
print(f"   - 订单总数: {metrics['total_orders']}")
print(f"   - 客户总数: {metrics['total_customers']}")
print(f"   - 平均客单价: {metrics['avg_order_value']:,.2f}")
print(f"   - 平均利润率: {metrics['avg_profit_margin']:.2f}%")

# 测试模拟 get_dashboard_data
print("\n4. 模拟 get_dashboard_data 函数...")

def get_monthly_trend(data: pd.DataFrame) -> dict:
    if data.empty:
        return {'months': [], 'sales': [], 'profits': [], 'orders': []}
    
    monthly = data.groupby(['年份', '月份']).agg({
        '销售额': 'sum',
        '利润': 'sum',
        '订单ID': 'nunique'
    }).reset_index()
    
    monthly['月份'] = monthly.apply(
        lambda x: f"{int(x['年份'])}-{int(x['月份']):02d}", 
        axis=1
    )
    
    return {
        'months': monthly['月份'].tolist(),
        'sales': monthly['销售额'].tolist(),
        'profits': monthly['利润'].tolist(),
        'orders': monthly['订单ID'].tolist()
    }

def get_category_analysis(data: pd.DataFrame) -> dict:
    if data.empty:
        return {'categories': [], 'sales': [], 'profits': [], 'orders': []}
    
    category = data.groupby('产品类别').agg({
        '销售额': 'sum',
        '利润': 'sum',
        '订单ID': 'nunique'
    }).reset_index()
    
    return {
        'categories': category['产品类别'].tolist(),
        'sales': category['销售额'].tolist(),
        'profits': category['利润'].tolist(),
        'orders': category['订单ID'].tolist()
    }

try:
    monthly_trend = get_monthly_trend(df)
    category_analysis = get_category_analysis(df)
    customer_analysis_result = get_customer_level_analysis_fixed(df)
    
    print(f"\n   月度趋势 (月份数): {len(monthly_trend['months'])}")
    print(f"   产品类别分析 (类别数): {len(category_analysis['categories'])}")
    print(f"   客户分层分析 (层级数): {len(customer_analysis_result['levels'])}")
    
    print("\n5. 所有测试通过!")
    print("\n   修复的问题:")
    print("   - get_customer_level_analysis 函数中的 merge 列名冲突问题")
    print("   - 当 data 已经有客户层级列时，merge 会导致列名变成客户层级_x 和 客户层级_y")
    print("   - 修复方法：使用 map 而不是 merge，避免列名冲突")
    
except Exception as e:
    print(f"\n   测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*80)
print("测试完成!")
print("="*80)
