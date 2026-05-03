"""
测试API函数
"""

import pandas as pd
import os
import sys

print("="*80)
print("测试API函数")
print("="*80)

# 复制app.py中的关键函数来测试

DATA_FILE = 'cleaned_sales_data.csv'
df = None

def load_data():
    global df
    if df is None:
        df = pd.read_csv(DATA_FILE)
        df['日期'] = pd.to_datetime(df['日期'])
        
        print(f"   读取数据后形状: {df.shape}")
        print(f"   列名: {df.columns.tolist()}")
        
        customer_analysis = df.groupby('客户ID').agg({
            '订单ID': 'count',
            '销售额': 'sum'
        }).rename(columns={'订单ID': '购买次数', '销售额': '总消费金额'})
        
        print(f"   客户分析形状: {customer_analysis.shape}")
        
        customer_analysis['客户层级'] = pd.cut(
            customer_analysis['总消费金额'],
            bins=[0, 1000, 3000, 10000, float('inf')],
            labels=['普通客户', '银卡客户', '金卡客户', 'VIP客户']
        )
        
        print(f"   客户层级分布:")
        print(customer_analysis['客户层级'].value_counts())
        
        # 合并方式1: left_on + right_index
        print(f"\n   尝试合并方式1...")
        df_merged1 = df.merge(
            customer_analysis[['客户层级']],
            left_on='客户ID',
            right_index=True,
            how='left'
        )
        print(f"   合并方式1后形状: {df_merged1.shape}")
        print(f"   合并方式1后列名: {df_merged1.columns.tolist()}")
        print(f"   客户层级缺失值: {df_merged1['客户层级'].isnull().sum()}")
        
        # 合并方式2: reset_index
        print(f"\n   尝试合并方式2...")
        customer_analysis_reset = customer_analysis.reset_index()
        df_merged2 = df.merge(
            customer_analysis_reset[['客户ID', '客户层级']],
            on='客户ID',
            how='left'
        )
        print(f"   合并方式2后形状: {df_merged2.shape}")
        print(f"   合并方式2后列名: {df_merged2.columns.tolist()}")
        print(f"   客户层级缺失值: {df_merged2['客户层级'].isnull().sum()}")
        
        # 使用合并方式2
        df = df_merged2
        print(f"\n   最终数据形状: {df.shape}")
        print(f"   数据加载成功！数据形状: {df.shape}")
    return df

def filter_data(
    start_date=None,
    end_date=None,
    cities=None,
    branches=None,
    categories=None,
    payment_methods=None,
    customer_levels=None
):
    data = load_data().copy()
    
    print(f"\n   筛选前数据形状: {data.shape}")
    
    if start_date:
        print(f"   按开始日期筛选: {start_date}")
        data = data[data['日期'] >= pd.to_datetime(start_date)]
    if end_date:
        print(f"   按结束日期筛选: {end_date}")
        data = data[data['日期'] <= pd.to_datetime(end_date)]
    if cities and cities != ['']:
        print(f"   按城市筛选: {cities}")
        data = data[data['城市'].isin(cities)]
    if branches and branches != ['']:
        print(f"   按分店筛选: {branches}")
        data = data[data['分店'].isin(branches)]
    if categories and categories != ['']:
        print(f"   按产品类别筛选: {categories}")
        data = data[data['产品类别'].isin(categories)]
    if payment_methods and payment_methods != ['']:
        print(f"   按支付方式筛选: {payment_methods}")
        data = data[data['支付方式'].isin(payment_methods)]
    if customer_levels and customer_levels != ['']:
        print(f"   按客户层级筛选: {customer_levels}")
        data = data[data['客户层级'].isin(customer_levels)]
    
    print(f"   筛选后数据形状: {data.shape}")
    return data

def calculate_metrics(data):
    if data.empty:
        print(f"   警告: 数据为空！")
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
    total_orders = len(data)
    total_customers = data['客户ID'].nunique()
    avg_order_value = data['销售额'].mean()
    avg_profit_margin = data['利润率'].mean()
    
    return {
        'total_sales': float(total_sales),
        'total_profit': float(total_profit),
        'total_orders': int(total_orders),
        'total_customers': int(total_customers),
        'avg_order_value': float(avg_order_value),
        'avg_profit_margin': float(avg_profit_margin)
    }

def get_unique_values():
    data = load_data()
    return {
        'cities': sorted(data['城市'].unique().tolist()),
        'branches': sorted(data['分店'].unique().tolist()),
        'categories': sorted(data['产品类别'].unique().tolist()),
        'payment_methods': sorted(data['支付方式'].unique().tolist()),
        'customer_levels': sorted(data['客户层级'].dropna().unique().tolist()),
        'min_date': data['日期'].min().strftime('%Y-%m-%d'),
        'max_date': data['日期'].max().strftime('%Y-%m-%d')
    }

# 测试1: 加载数据
print("\n1. 测试数据加载...")
try:
    data = load_data()
    print(f"   数据加载成功! 形状: {data.shape}")
    print(f"   列名: {data.columns.tolist()}")
except Exception as e:
    print(f"   数据加载失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试2: 获取唯一值
print("\n2. 测试获取唯一值...")
try:
    unique_vals = get_unique_values()
    print(f"   城市: {unique_vals['cities']}")
    print(f"   分店: {unique_vals['branches']}")
    print(f"   产品类别: {unique_vals['categories']}")
    print(f"   支付方式: {unique_vals['payment_methods']}")
    print(f"   客户层级: {unique_vals['customer_levels']}")
    print(f"   日期范围: {unique_vals['min_date']} 到 {unique_vals['max_date']}")
except Exception as e:
    print(f"   获取唯一值失败: {e}")
    import traceback
    traceback.print_exc()

# 测试3: 无筛选条件时的筛选
print("\n3. 测试无筛选条件...")
try:
    filtered_data = filter_data()
    print(f"   无筛选条件时数据形状: {filtered_data.shape}")
    
    metrics = calculate_metrics(filtered_data)
    print(f"\n   核心指标:")
    print(f"   总销售额: {metrics['total_sales']:,.2f}")
    print(f"   总利润: {metrics['total_profit']:,.2f}")
    print(f"   订单总数: {metrics['total_orders']}")
    print(f"   客户总数: {metrics['total_customers']}")
    print(f"   平均客单价: {metrics['avg_order_value']:,.2f}")
    print(f"   平均利润率: {metrics['avg_profit_margin']:.2f}%")
except Exception as e:
    print(f"   测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试4: 按城市筛选
print("\n4. 测试按城市筛选（北京）...")
try:
    filtered_data = filter_data(cities=['北京'])
    print(f"   筛选后数据形状: {filtered_data.shape}")
    
    metrics = calculate_metrics(filtered_data)
    print(f"\n   核心指标:")
    print(f"   总销售额: {metrics['total_sales']:,.2f}")
    print(f"   总利润: {metrics['total_profit']:,.2f}")
    print(f"   订单总数: {metrics['total_orders']}")
except Exception as e:
    print(f"   测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试5: 检查客户层级列
print("\n5. 检查客户层级列...")
try:
    print(f"   客户层级列是否存在: {'客户层级' in df.columns}")
    print(f"   客户层级唯一值: {df['客户层级'].unique().tolist()}")
    print(f"   客户层级缺失值数量: {df['客户层级'].isnull().sum()}")
    print(f"   客户层级值计数:")
    print(df['客户层级'].value_counts())
except Exception as e:
    print(f"   检查失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*80)
print("测试完成!")
print("="*80)
