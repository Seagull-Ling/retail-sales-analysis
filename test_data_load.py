"""
测试数据加载
"""

import pandas as pd
import os
import sys

print("="*80)
print("测试数据加载")
print("="*80)

# 检查文件是否存在
data_file = 'cleaned_sales_data.csv'
print(f"\n1. 检查数据文件是否存在: {data_file}")
if os.path.exists(data_file):
    print(f"   文件存在: {os.path.getsize(data_file)} 字节")
else:
    print(f"   文件不存在")
    sys.exit(1)

# 读取数据
print("\n2. 读取CSV文件...")
try:
    df = pd.read_csv(data_file)
    print(f"   数据读取成功! 形状: {df.shape}")
    print(f"   列数: {len(df.columns)}")
    print(f"   行数: {len(df)}")
except Exception as e:
    print(f"   读取失败: {e}")
    sys.exit(1)

# 查看列名
print("\n3. 数据列名:")
print(f"   {df.columns.tolist()}")

# 查看数据类型
print("\n4. 数据类型:")
print(df.dtypes)

# 检查日期列
print("\n5. 检查日期列...")
print(f"   原始日期列类型: {df['日期'].dtype}")
print(f"   前5个日期值: {df['日期'].head().tolist()}")

# 转换日期
try:
    df['日期'] = pd.to_datetime(df['日期'])
    print(f"   日期转换成功! 类型: {df['日期'].dtype}")
    print(f"   最小日期: {df['日期'].min()}")
    print(f"   最大日期: {df['日期'].max()}")
except Exception as e:
    print(f"   日期转换失败: {e}")

# 检查客户ID
print("\n6. 检查客户ID...")
print(f"   客户ID唯一值数量: {df['客户ID'].nunique()}")
print(f"   客户ID前10个值: {df['客户ID'].head(10).tolist()}")
print(f"   是否有缺失值: {df['客户ID'].isnull().sum()}")

# 计算客户层级
print("\n7. 计算客户层级...")
customer_analysis = df.groupby('客户ID').agg({
    '订单ID': 'count',
    '销售额': 'sum'
}).rename(columns={'订单ID': '购买次数', '销售额': '总消费金额'})

print(f"   客户分析完成! 形状: {customer_analysis.shape}")
print(f"   客户分析列名: {customer_analysis.columns.tolist()}")
print(f"   客户分析索引: {customer_analysis.index[:5].tolist()}...")

# 检查分箱
print("\n8. 检查客户层级分箱...")
try:
    customer_analysis['客户层级'] = pd.cut(
        customer_analysis['总消费金额'],
        bins=[0, 1000, 3000, 10000, float('inf')],
        labels=['普通客户', '银卡客户', '金卡客户', 'VIP客户']
    )
    print(f"   客户层级计算完成!")
    print(f"   客户层级分布:")
    print(customer_analysis['客户层级'].value_counts())
    print(f"   客户层级是否有缺失值: {customer_analysis['客户层级'].isnull().sum()}")
except Exception as e:
    print(f"   客户层级计算失败: {e}")
    import traceback
    traceback.print_exc()

# 检查合并
print("\n9. 检查数据合并...")
print(f"   原始df的客户ID列是否存在: {'客户ID' in df.columns}")
print(f"   customer_analysis的索引类型: {type(customer_analysis.index)}")

# 尝试不同的合并方式
print("\n   尝试合并方式1: merge on 客户ID...")
try:
    df_merged1 = df.merge(
        customer_analysis[['客户层级']],
        left_on='客户ID',
        right_index=True,
        how='left'
    )
    print(f"   合并方式1成功! 形状: {df_merged1.shape}")
    print(f"   客户层级是否有缺失值: {df_merged1['客户层级'].isnull().sum()}")
    print(f"   客户层级前10个值: {df_merged1['客户层级'].head(10).tolist()}")
except Exception as e:
    print(f"   合并方式1失败: {e}")
    import traceback
    traceback.print_exc()

print("\n   尝试合并方式2: reset_index后merge...")
try:
    customer_analysis_reset = customer_analysis.reset_index()
    print(f"   reset_index后列名: {customer_analysis_reset.columns.tolist()}")
    
    df_merged2 = df.merge(
        customer_analysis_reset[['客户ID', '客户层级']],
        on='客户ID',
        how='left'
    )
    print(f"   合并方式2成功! 形状: {df_merged2.shape}")
    print(f"   客户层级是否有缺失值: {df_merged2['客户层级'].isnull().sum()}")
    print(f"   客户层级前10个值: {df_merged2['客户层级'].head(10).tolist()}")
except Exception as e:
    print(f"   合并方式2失败: {e}")
    import traceback
    traceback.print_exc()

# 检查最终数据
print("\n10. 检查最终数据...")
df_final = df_merged2 if 'df_merged2' in locals() else df_merged1

print(f"   最终数据形状: {df_final.shape}")
print(f"   最终数据列名: {df_final.columns.tolist()}")

# 计算一些指标
print("\n11. 计算核心指标...")
total_sales = df_final['销售额'].sum()
total_profit = df_final['利润'].sum()
total_orders = len(df_final)
total_customers = df_final['客户ID'].nunique()
avg_order_value = df_final['销售额'].mean()
avg_profit_margin = df_final['利润率'].mean()

print(f"   总销售额: {total_sales:,.2f}")
print(f"   总利润: {total_profit:,.2f}")
print(f"   订单总数: {total_orders:,} 笔")
print(f"   客户总数: {total_customers} 位")
print(f"   平均客单价: {avg_order_value:,.2f}")
print(f"   平均利润率: {avg_profit_margin:.2f}%")

# 检查唯一值
print("\n12. 检查筛选选项...")
print(f"   城市: {sorted(df_final['城市'].unique().tolist())}")
print(f"   分店: {sorted(df_final['分店'].unique().tolist())}")
print(f"   产品类别: {sorted(df_final['产品类别'].unique().tolist())}")
print(f"   支付方式: {sorted(df_final['支付方式'].unique().tolist())}")
print(f"   客户层级: {sorted(df_final['客户层级'].dropna().unique().tolist())}")
print(f"   最小日期: {df_final['日期'].min().strftime('%Y-%m-%d')}")
print(f"   最大日期: {df_final['日期'].max().strftime('%Y-%m-%d')}")

print("\n" + "="*80)
print("测试完成! 数据加载正常")
print("="*80)
