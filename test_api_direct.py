"""
直接测试API函数
"""

import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
print(f"项目根目录: {BASE_DIR}")

DATA_FILE = os.path.join(BASE_DIR, 'cleaned_sales_data.csv')
print(f"数据文件路径: {DATA_FILE}")
print(f"数据文件是否存在: {os.path.exists(DATA_FILE)}")

import pandas as pd

df = None

def load_data():
    global df
    if df is None:
        print("\n[INFO] 开始加载数据...")
        print(f"[INFO] 数据文件: {DATA_FILE}")
        
        if not os.path.exists(DATA_FILE):
            print(f"[ERROR] 数据文件不存在: {DATA_FILE}")
            raise FileNotFoundError(f"数据文件不存在: {DATA_FILE}")
        
        try:
            df = pd.read_csv(DATA_FILE)
            print(f"[INFO] CSV读取成功，行数: {len(df)}, 列数: {len(df.columns)}")
            print(f"[INFO] 列名: {df.columns.tolist()}")
        except Exception as e:
            print(f"[ERROR] 读取CSV失败: {e}")
            import traceback
            traceback.print_exc()
            raise
        
        try:
            df['日期'] = pd.to_datetime(df['日期'])
            print(f"[INFO] 日期转换成功")
        except Exception as e:
            print(f"[ERROR] 日期转换失败: {e}")
            import traceback
            traceback.print_exc()
            raise
        
        print("[INFO] 开始计算客户层级...")
        try:
            customer_analysis = df.groupby('客户ID').agg({
                '订单ID': 'count',
                '销售额': 'sum'
            }).rename(columns={'订单ID': '购买次数', '销售额': '总消费金额'})
            
            print(f"[INFO] 客户分析完成，客户数量: {len(customer_analysis)}")
            
            customer_analysis['客户层级'] = pd.cut(
                customer_analysis['总消费金额'],
                bins=[0, 1000, 3000, 10000, float('inf')],
                labels=['普通客户', '银卡客户', '金卡客户', 'VIP客户']
            )
            
            print(f"[INFO] 客户层级分布:")
            print(customer_analysis['客户层级'].value_counts())
            
            customer_analysis_reset = customer_analysis.reset_index()
            print(f"[INFO] reset_index后列名: {customer_analysis_reset.columns.tolist()}")
            
            df = df.merge(
                customer_analysis_reset[['客户ID', '客户层级']],
                on='客户ID',
                how='left'
            )
            
            print(f"[INFO] 合并后数据形状: {df.shape}")
            print(f"[INFO] 合并后列名: {df.columns.tolist()}")
            print(f"[INFO] 客户层级缺失值数量: {df['客户层级'].isnull().sum()}")
            
        except Exception as e:
            print(f"[ERROR] 客户层级计算失败: {e}")
            import traceback
            traceback.print_exc()
            raise
        
        print(f"[INFO] 数据加载成功！数据形状: {df.shape}")
        print(f"[INFO] 总销售额: {df['销售额'].sum():,.2f}")
        print(f"[INFO] 总订单数: {len(df)}")
        print(f"[INFO] 客户数量: {df['客户ID'].nunique()}")
        
    return df

def get_unique_values():
    print("[DEBUG] get_unique_values被调用")
    data = load_data()
    
    result = {
        'cities': sorted(data['城市'].unique().tolist()),
        'branches': sorted(data['分店'].unique().tolist()),
        'categories': sorted(data['产品类别'].unique().tolist()),
        'payment_methods': sorted(data['支付方式'].unique().tolist()),
        'customer_levels': sorted(data['客户层级'].dropna().unique().tolist()),
        'min_date': data['日期'].min().strftime('%Y-%m-%d'),
        'max_date': data['日期'].max().strftime('%Y-%m-%d')
    }
    
    print(f"[DEBUG] get_unique_values结果: {result}")
    return result

def calculate_metrics(data):
    print(f"[DEBUG] calculate_metrics被调用，数据形状: {data.shape}")
    
    if data.empty:
        print("[WARNING] 数据为空，返回默认值")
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
    
    result = {
        'total_sales': float(total_sales),
        'total_profit': float(total_profit),
        'total_orders': int(total_orders),
        'total_customers': int(total_customers),
        'avg_order_value': float(avg_order_value),
        'avg_profit_margin': float(avg_profit_margin)
    }
    
    print(f"[DEBUG] calculate_metrics结果: {result}")
    return result

print("="*80)
print("测试API函数")
print("="*80)

# 测试1: 加载数据
print("\n1. 测试数据加载...")
try:
    data = load_data()
    print(f"数据加载成功! 形状: {data.shape}")
except Exception as e:
    print(f"数据加载失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试2: 获取唯一值
print("\n2. 测试获取唯一值...")
try:
    unique_vals = get_unique_values()
    print(f"获取唯一值成功!")
    print(f"城市: {unique_vals['cities']}")
    print(f"日期范围: {unique_vals['min_date']} 到 {unique_vals['max_date']}")
except Exception as e:
    print(f"获取唯一值失败: {e}")
    import traceback
    traceback.print_exc()

# 测试3: 计算指标
print("\n3. 测试计算指标...")
try:
    metrics = calculate_metrics(df)
    print(f"计算指标成功!")
    print(f"总销售额: {metrics['total_sales']:,.2f}")
    print(f"总利润: {metrics['total_profit']:,.2f}")
    print(f"订单总数: {metrics['total_orders']}")
    print(f"客户总数: {metrics['total_customers']}")
    print(f"平均客单价: {metrics['avg_order_value']:,.2f}")
    print(f"平均利润率: {metrics['avg_profit_margin']:.2f}%")
except Exception as e:
    print(f"计算指标失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*80)
print("测试完成!")
print("="*80)
