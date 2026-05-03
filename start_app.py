"""
启动零售销售数据分析仪表板
"""

import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

print("="*80)
print("零售销售数据分析仪表板")
print("="*80)

print(f"\n项目根目录: {BASE_DIR}")

# 检查数据文件
DATA_FILE = os.path.join(BASE_DIR, 'cleaned_sales_data.csv')
print(f"数据文件: {DATA_FILE}")
print(f"数据文件是否存在: {os.path.exists(DATA_FILE)}")

if not os.path.exists(DATA_FILE):
    print("\n错误: 数据文件不存在!")
    sys.exit(1)

# 导入app模块
print("\n正在导入app模块...")
try:
    import app
    print("app模块导入成功!")
except Exception as e:
    print(f"app模块导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 检查数据是否加载
print(f"\ndf 是否为 None: {app.df is None}")
if app.df is None:
    print("尝试加载数据...")
    try:
        app.load_data()
        print(f"数据加载成功! 记录数: {len(app.df)}")
    except Exception as e:
        print(f"数据加载失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
else:
    print(f"数据已加载! 记录数: {len(app.df)}")

# 启动服务器
print("\n" + "="*80)
print("启动服务器...")
print("访问地址: http://localhost:8000")
print("按 Ctrl+C 停止服务器")
print("="*80)

import uvicorn
uvicorn.run(app.app, host="127.0.0.1", port=8000)
