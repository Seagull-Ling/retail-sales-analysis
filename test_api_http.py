"""
测试HTTP API
"""

import urllib.request
import json

print("="*80)
print("测试HTTP API")
print("="*80)

BASE_URL = "http://localhost:8000"

# 测试1: 访问首页
print("\n1. 测试访问首页...")
try:
    response = urllib.request.urlopen(f"{BASE_URL}/", timeout=5)
    content = response.read().decode('utf-8')
    print(f"   首页访问成功! 内容长度: {len(content)} 字节")
    print(f"   状态码: {response.status}")
except Exception as e:
    print(f"   首页访问失败: {e}")

# 测试2: 访问 /api/filters
print("\n2. 测试访问 /api/filters...")
try:
    response = urllib.request.urlopen(f"{BASE_URL}/api/filters", timeout=5)
    content = response.read().decode('utf-8')
    data = json.loads(content)
    print(f"   /api/filters 访问成功!")
    print(f"   城市: {data.get('cities', [])}")
    print(f"   日期范围: {data.get('min_date', '')} 到 {data.get('max_date', '')}")
    print(f"   客户层级: {data.get('customer_levels', [])}")
except Exception as e:
    print(f"   /api/filters 访问失败: {e}")
    import traceback
    traceback.print_exc()

# 测试3: 访问 /api/dashboard
print("\n3. 测试访问 /api/dashboard...")
try:
    response = urllib.request.urlopen(f"{BASE_URL}/api/dashboard", timeout=10)
    content = response.read().decode('utf-8')
    data = json.loads(content)
    print(f"   /api/dashboard 访问成功!")
    
    metrics = data.get('metrics', {})
    print(f"\n   核心指标:")
    print(f"   - 总销售额: {metrics.get('total_sales', 0):,.2f}")
    print(f"   - 总利润: {metrics.get('total_profit', 0):,.2f}")
    print(f"   - 订单总数: {metrics.get('total_orders', 0)}")
    print(f"   - 客户总数: {metrics.get('total_customers', 0)}")
    print(f"   - 平均客单价: {metrics.get('avg_order_value', 0):,.2f}")
    print(f"   - 平均利润率: {metrics.get('avg_profit_margin', 0):.2f}%")
    
    monthly_trend = data.get('monthly_trend', {})
    print(f"\n   月度趋势 (月份数): {len(monthly_trend.get('months', []))}")
    
    category_analysis = data.get('category_analysis', {})
    print(f"   产品类别分析 (类别数): {len(category_analysis.get('categories', []))}")
    
except Exception as e:
    print(f"   /api/dashboard 访问失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*80)
print("测试完成!")
print("="*80)
