"""
零售销售数据分析交互式仪表板 - FastAPI后端
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.requests import Request
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import io
import os
import sys
import warnings

warnings.filterwarnings('ignore')

plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
print(f"[INFO] 项目根目录: {BASE_DIR}")

DATA_FILE = os.path.join(BASE_DIR, 'cleaned_sales_data.csv')
EXPORT_DIR = os.path.join(BASE_DIR, 'exports')
STATIC_DIR = os.path.join(BASE_DIR, 'static')
TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')

print(f"[INFO] 数据文件路径: {DATA_FILE}")
print(f"[INFO] 数据文件是否存在: {os.path.exists(DATA_FILE)}")

if not os.path.exists(EXPORT_DIR):
    os.makedirs(EXPORT_DIR)
    print(f"[INFO] 创建导出目录: {EXPORT_DIR}")

if not os.path.exists(STATIC_DIR):
    os.makedirs(STATIC_DIR)
    print(f"[INFO] 创建静态文件目录: {STATIC_DIR}")

df = None

app = FastAPI(title="零售销售数据分析仪表板")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

def load_data():
    global df
    if df is None:
        print("[INFO] 开始加载数据...")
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
            raise
        
        try:
            df['日期'] = pd.to_datetime(df['日期'])
            print(f"[INFO] 日期转换成功")
        except Exception as e:
            print(f"[ERROR] 日期转换失败: {e}")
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

def filter_data(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    cities: Optional[List[str]] = None,
    branches: Optional[List[str]] = None,
    categories: Optional[List[str]] = None,
    payment_methods: Optional[List[str]] = None,
    customer_levels: Optional[List[str]] = None
) -> pd.DataFrame:
    print(f"[DEBUG] filter_data被调用")
    print(f"[DEBUG] start_date: {start_date}")
    print(f"[DEBUG] end_date: {end_date}")
    print(f"[DEBUG] cities: {cities}")
    print(f"[DEBUG] branches: {branches}")
    print(f"[DEBUG] categories: {categories}")
    print(f"[DEBUG] payment_methods: {payment_methods}")
    print(f"[DEBUG] customer_levels: {customer_levels}")
    
    data = load_data().copy()
    print(f"[DEBUG] 筛选前数据形状: {data.shape}")
    
    if start_date:
        print(f"[DEBUG] 按开始日期筛选: {start_date}")
        data = data[data['日期'] >= pd.to_datetime(start_date)]
    if end_date:
        print(f"[DEBUG] 按结束日期筛选: {end_date}")
        data = data[data['日期'] <= pd.to_datetime(end_date)]
    if cities and cities != ['']:
        print(f"[DEBUG] 按城市筛选: {cities}")
        data = data[data['城市'].isin(cities)]
    if branches and branches != ['']:
        print(f"[DEBUG] 按分店筛选: {branches}")
        data = data[data['分店'].isin(branches)]
    if categories and categories != ['']:
        print(f"[DEBUG] 按产品类别筛选: {categories}")
        data = data[data['产品类别'].isin(categories)]
    if payment_methods and payment_methods != ['']:
        print(f"[DEBUG] 按支付方式筛选: {payment_methods}")
        data = data[data['支付方式'].isin(payment_methods)]
    if customer_levels and customer_levels != ['']:
        print(f"[DEBUG] 按客户层级筛选: {customer_levels}")
        data = data[data['客户层级'].isin(customer_levels)]
    
    print(f"[DEBUG] 筛选后数据形状: {data.shape}")
    return data

def get_unique_values() -> Dict[str, List[str]]:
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

def calculate_metrics(data: pd.DataFrame) -> Dict[str, Any]:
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

def get_monthly_trend(data: pd.DataFrame) -> Dict[str, Any]:
    if data.empty:
        return {'months': [], 'sales': [], 'profits': [], 'orders': []}
    
    monthly = data.groupby('月份').agg({
        '销售额': 'sum',
        '利润': 'sum',
        '订单ID': 'count'
    }).rename(columns={'订单ID': '订单数'})
    
    return {
        'months': monthly.index.tolist(),
        'sales': monthly['销售额'].tolist(),
        'profits': monthly['利润'].tolist(),
        'orders': monthly['订单数'].tolist()
    }

def get_category_analysis(data: pd.DataFrame) -> Dict[str, Any]:
    if data.empty:
        return {'categories': [], 'sales': [], 'profits': [], 'orders': []}
    
    category = data.groupby('产品类别').agg({
        '销售额': 'sum',
        '利润': 'sum',
        '订单ID': 'count',
        '利润率': 'mean'
    }).rename(columns={'订单ID': '订单数'}).sort_values('销售额', ascending=False)
    
    return {
        'categories': category.index.tolist(),
        'sales': category['销售额'].tolist(),
        'profits': category['利润'].tolist(),
        'orders': category['订单数'].tolist(),
        'profit_margins': category['利润率'].tolist()
    }

def get_top_products(data: pd.DataFrame, top_n: int = 10) -> Dict[str, Any]:
    if data.empty:
        return {'products': [], 'sales': [], 'quantities': [], 'orders': []}
    
    products = data.groupby('产品名称').agg({
        '销售额': 'sum',
        '数量': 'sum',
        '订单ID': 'count'
    }).rename(columns={'订单ID': '订单数'}).sort_values('销售额', ascending=False).head(top_n)
    
    return {
        'products': products.index.tolist(),
        'sales': products['销售额'].tolist(),
        'quantities': products['数量'].tolist(),
        'orders': products['订单数'].tolist()
    }

def get_city_analysis(data: pd.DataFrame) -> Dict[str, Any]:
    if data.empty:
        return {'cities': [], 'sales': [], 'profits': [], 'orders': []}
    
    city = data.groupby('城市').agg({
        '销售额': 'sum',
        '利润': 'sum',
        '订单ID': 'count'
    }).rename(columns={'订单ID': '订单数'}).sort_values('销售额', ascending=False)
    
    return {
        'cities': city.index.tolist(),
        'sales': city['销售额'].tolist(),
        'profits': city['利润'].tolist(),
        'orders': city['订单数'].tolist()
    }

def get_customer_level_analysis(data: pd.DataFrame) -> Dict[str, Any]:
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

def get_correlation_analysis(data: pd.DataFrame) -> Dict[str, Any]:
    if data.empty:
        return {'variables': [], 'correlation_matrix': []}
    
    variables = ['单价', '数量', '销售额', '成本', '利润', '利润率']
    correlation_matrix = data[variables].corr()
    
    return {
        'variables': variables,
        'correlation_matrix': correlation_matrix.values.tolist()
    }

class CorrelationRequest(BaseModel):
    variable_x: str
    variable_y: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    cities: Optional[List[str]] = None
    branches: Optional[List[str]] = None
    categories: Optional[List[str]] = None
    payment_methods: Optional[List[str]] = None
    customer_levels: Optional[List[str]] = None

def calculate_pair_correlation(
    data: pd.DataFrame, 
    var_x: str, 
    var_y: str
) -> Dict[str, Any]:
    if data.empty or var_x not in data.columns or var_y not in data.columns:
        return {
            'correlation': 0,
            'x_values': [],
            'y_values': [],
            'interpretation': '数据不足',
            'conclusion': '无法进行分析'
        }
    
    corr = data[var_x].corr(data[var_y])
    
    def interpret_correlation(c: float) -> str:
        abs_c = abs(c)
        if abs_c >= 0.8:
            strength = "强"
        elif abs_c >= 0.5:
            strength = "中等"
        elif abs_c >= 0.3:
            strength = "弱"
        else:
            strength = "几乎没有"
        
        if c > 0:
            direction = "正相关"
        elif c < 0:
            direction = "负相关"
        else:
            direction = "无相关"
        
        return f"{strength}{direction}"
    
    def generate_conclusion(c: float, var_x: str, var_y: str) -> str:
        abs_c = abs(c)
        if abs_c >= 0.7:
            if c > 0:
                return f"{var_x}与{var_y}呈现强正相关关系，{var_x}增加时{var_y}显著增加。"
            else:
                return f"{var_x}与{var_y}呈现强负相关关系，{var_x}增加时{var_y}显著减少。"
        elif abs_c >= 0.4:
            if c > 0:
                return f"{var_x}与{var_y}呈现中等正相关关系，{var_x}增加时{var_y}倾向于增加。"
            else:
                return f"{var_x}与{var_y}呈现中等负相关关系，{var_x}增加时{var_y}倾向于减少。"
        elif abs_c >= 0.2:
            if c > 0:
                return f"{var_x}与{var_y}呈现弱正相关关系，相关性不明显。"
            else:
                return f"{var_x}与{var_y}呈现弱负相关关系，相关性不明显。"
        else:
            return f"{var_x}与{var_y}之间几乎没有线性相关关系。"
    
    return {
        'correlation': float(corr),
        'x_values': data[var_x].tolist(),
        'y_values': data[var_y].tolist(),
        'interpretation': interpret_correlation(corr),
        'conclusion': generate_conclusion(corr, var_x, var_y)
    }

def export_chart(
    data: pd.DataFrame,
    chart_type: str,
    filename: str
) -> str:
    if data.empty:
        raise HTTPException(status_code=400, detail="数据为空，无法导出图表")
    
    filepath = os.path.join(EXPORT_DIR, filename)
    
    if chart_type == 'monthly_trend':
        fig, axes = plt.subplots(2, 1, figsize=(14, 10))
        monthly = get_monthly_trend(data)
        
        axes[0].plot(monthly['months'], monthly['sales'], 
                     marker='o', linewidth=2, markersize=8, color='#2E86AB')
        axes[0].fill_between(monthly['months'], monthly['sales'], alpha=0.3, color='#2E86AB')
        axes[0].set_title('月度销售额趋势', fontsize=16, fontweight='bold', pad=20)
        axes[0].set_xlabel('月份', fontsize=12)
        axes[0].set_ylabel('销售额', fontsize=12)
        axes[0].grid(True, alpha=0.3)
        axes[0].set_xticks(range(1, 13))
        
        axes[1].bar(monthly['months'], monthly['orders'], 
                    color='#A23B72', alpha=0.7, edgecolor='black')
        axes[1].set_title('月度订单数趋势', fontsize=16, fontweight='bold', pad=20)
        axes[1].set_xlabel('月份', fontsize=12)
        axes[1].set_ylabel('订单数', fontsize=12)
        axes[1].grid(True, alpha=0.3, axis='y')
        axes[1].set_xticks(range(1, 13))
        
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
    elif chart_type == 'category_analysis':
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        category = get_category_analysis(data)
        
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']
        explode = [0.05 if i == 0 else 0 for i in range(len(category['categories']))]
        
        axes[0].pie(category['sales'], labels=category['categories'], autopct='%1.1f%%',
                    startangle=90, colors=colors[:len(category['categories'])], 
                    explode=explode[:len(category['categories'])], shadow=True)
        axes[0].set_title('产品类别销售额占比', fontsize=16, fontweight='bold')
        
        axes[1].barh(range(len(category['categories'])), category['sales'], 
                     color=colors[:len(category['categories'])], edgecolor='black', alpha=0.8)
        axes[1].set_yticks(range(len(category['categories'])))
        axes[1].set_yticklabels(category['categories'])
        axes[1].set_title('各产品类别销售额对比', fontsize=16, fontweight='bold')
        axes[1].set_xlabel('销售额', fontsize=12)
        axes[1].grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
    elif chart_type == 'top_products':
        plt.figure(figsize=(14, 8))
        products = get_top_products(data)
        
        plt.barh(range(len(products['products'])), products['sales'],
                 color=plt.cm.viridis(np.linspace(0.3, 0.9, len(products['products']))),
                 edgecolor='black', alpha=0.85)
        
        plt.yticks(range(len(products['products'])), products['products'])
        plt.xlabel('销售额', fontsize=12, fontweight='bold')
        plt.title('TOP10热销产品排行', fontsize=16, fontweight='bold', pad=20)
        plt.grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
    elif chart_type == 'city_analysis':
        fig, ax = plt.subplots(figsize=(12, 6))
        city = get_city_analysis(data)
        
        bars = ax.bar(range(len(city['cities'])), city['sales'],
                      color='#FF6B6B', alpha=0.7, edgecolor='black')
        ax.set_xticks(range(len(city['cities'])))
        ax.set_xticklabels(city['cities'])
        ax.set_title('各城市销售额对比', fontsize=16, fontweight='bold', pad=20)
        ax.set_ylabel('销售额', fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
    elif chart_type == 'customer_analysis':
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        customer = get_customer_level_analysis(data)
        
        colors_customer = ['#FFD93D', '#6BCB77', '#4D96FF', '#FF6B9D']
        
        axes[0].pie(customer['counts'], labels=customer['levels'], 
                    autopct='%1.1f%%', startangle=90, 
                    colors=colors_customer[:len(customer['levels'])], shadow=True)
        axes[0].set_title('客户等级分布', fontsize=16, fontweight='bold')
        
        axes[1].bar(range(len(customer['levels'])), customer['sales'],
                    color=colors_customer[:len(customer['levels'])], alpha=0.8, edgecolor='black')
        axes[1].set_xticks(range(len(customer['levels'])))
        axes[1].set_xticklabels(customer['levels'])
        axes[1].set_title('各等级客户销售额贡献', fontsize=16, fontweight='bold')
        axes[1].set_ylabel('销售额', fontsize=12)
        axes[1].grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
    elif chart_type == 'correlation_heatmap':
        plt.figure(figsize=(10, 8))
        correlation = get_correlation_analysis(data)
        
        corr_matrix = pd.DataFrame(
            correlation['correlation_matrix'],
            index=correlation['variables'],
            columns=correlation['variables']
        )
        
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
                    center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8})
        
        plt.title('变量相关性分析热力图', fontsize=16, fontweight='bold', pad=20)
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
    
    return filepath

def export_data(data: pd.DataFrame, format: str = 'csv') -> str:
    if data.empty:
        raise HTTPException(status_code=400, detail="数据为空，无法导出")
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    if format == 'csv':
        filename = f'sales_data_{timestamp}.csv'
        filepath = os.path.join(EXPORT_DIR, filename)
        data.to_csv(filepath, index=False, encoding='utf-8-sig')
    elif format == 'excel':
        filename = f'sales_data_{timestamp}.xlsx'
        filepath = os.path.join(EXPORT_DIR, filename)
        data.to_excel(filepath, index=False, engine='openpyxl')
    else:
        raise HTTPException(status_code=400, detail="不支持的导出格式")
    
    return filepath

def generate_pdf_report(data: pd.DataFrame) -> str:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'sales_report_{timestamp}.pdf'
    filepath = os.path.join(EXPORT_DIR, filename)
    
    doc = SimpleDocTemplate(filepath, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=24,
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        spaceBefore=20,
        spaceAfter=10
    )
    
    story.append(Paragraph('零售销售数据分析报告', title_style))
    story.append(Paragraph(f'生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 
                           styles['Normal']))
    story.append(Spacer(1, 20))
    
    metrics = calculate_metrics(data)
    
    story.append(Paragraph('一、核心指标概览', heading_style))
    
    metric_data = [
        ['指标', '数值'],
        ['总销售额', f'{metrics["total_sales"]:,.2f}'],
        ['总利润', f'{metrics["total_profit"]:,.2f}'],
        ['订单总数', f'{metrics["total_orders"]:,} 笔'],
        ['客户总数', f'{metrics["total_customers"]} 位'],
        ['平均客单价', f'{metrics["avg_order_value"]:,.2f}'],
        ['平均利润率', f'{metrics["avg_profit_margin"]:.2f}%']
    ]
    
    metric_table = Table(metric_data, colWidths=[2*inch, 3*inch])
    metric_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4A90E2')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F5F7FA')),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#D0D0D0')),
        ('FONTSIZE', (0, 1), (-1, -1), 11),
    ]))
    story.append(metric_table)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph('二、销售趋势分析', heading_style))
    monthly_chart_path = export_chart(data, 'monthly_trend', f'temp_monthly_{timestamp}.png')
    img = Image(monthly_chart_path, width=7*inch, height=5*inch)
    story.append(img)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph('三、产品类别分析', heading_style))
    category_chart_path = export_chart(data, 'category_analysis', f'temp_category_{timestamp}.png')
    img = Image(category_chart_path, width=7*inch, height=3*inch)
    story.append(img)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph('四、地区销售分析', heading_style))
    city_chart_path = export_chart(data, 'city_analysis', f'temp_city_{timestamp}.png')
    img = Image(city_chart_path, width=7*inch, height=3*inch)
    story.append(img)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph('五、客户分层分析', heading_style))
    customer_chart_path = export_chart(data, 'customer_analysis', f'temp_customer_{timestamp}.png')
    img = Image(customer_chart_path, width=7*inch, height=3*inch)
    story.append(img)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph('六、关键发现总结', heading_style))
    
    monthly = get_monthly_trend(data)
    category = get_category_analysis(data)
    city = get_city_analysis(data)
    
    summary_points = []
    if monthly['sales']:
        best_month_idx = monthly['sales'].index(max(monthly['sales']))
        summary_points.append(f"销售高峰月份: {monthly['months'][best_month_idx]}月")
    if category['categories']:
        summary_points.append(f"最畅销类别: {category['categories'][0]}")
    if city['cities']:
        summary_points.append(f"销售冠军城市: {city['cities'][0]}")
    
    for point in summary_points:
        story.append(Paragraph(f" {point}", styles['Normal']))
        story.append(Spacer(1, 5))
    
    doc.build(story)
    
    temp_files = [monthly_chart_path, category_chart_path, city_chart_path, customer_chart_path]
    for temp_file in temp_files:
        if os.path.exists(temp_file):
            os.remove(temp_file)
    
    return filepath

@app.on_event("startup")
async def startup_event():
    print("="*80)
    print("应用启动中...")
    print("="*80)
    try:
        load_data()
        print("="*80)
        print("数据预加载完成!")
        print(f"总记录数: {len(df)}")
        print(f"总销售额: {df['销售额'].sum():,.2f}")
        print("="*80)
    except Exception as e:
        print(f"[ERROR] 启动时数据加载失败: {e}")
        import traceback
        traceback.print_exc()

@app.get("/")
async def root(request: Request):
    print("[DEBUG] 首页被访问")
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/filters")
async def get_filters():
    print("[DEBUG] /api/filters 被调用")
    try:
        result = get_unique_values()
        print(f"[DEBUG] /api/filters 返回: {result}")
        return JSONResponse(content=result)
    except Exception as e:
        print(f"[ERROR] /api/filters 失败: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/dashboard")
async def get_dashboard_data(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    cities: Optional[List[str]] = Query(None),
    branches: Optional[List[str]] = Query(None),
    categories: Optional[List[str]] = Query(None),
    payment_methods: Optional[List[str]] = Query(None),
    customer_levels: Optional[List[str]] = Query(None)
):
    print("[DEBUG] /api/dashboard 被调用")
    try:
        data = filter_data(
            start_date, end_date, cities, branches, categories, payment_methods, customer_levels
        )
        
        metrics = calculate_metrics(data)
        print(f"[DEBUG] 指标计算结果: {metrics}")
        
        result = {
            'metrics': metrics,
            'monthly_trend': get_monthly_trend(data),
            'category_analysis': get_category_analysis(data),
            'top_products': get_top_products(data),
            'city_analysis': get_city_analysis(data),
            'customer_analysis': get_customer_level_analysis(data),
            'correlation_analysis': get_correlation_analysis(data)
        }
        
        print(f"[DEBUG] /api/dashboard 返回数据包含 metrics: {result['metrics']}")
        return JSONResponse(content=result)
    except Exception as e:
        print(f"[ERROR] /api/dashboard 失败: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/correlation")
async def get_pair_correlation(request: CorrelationRequest):
    print("[DEBUG] /api/correlation 被调用")
    try:
        data = filter_data(
            request.start_date, request.end_date, request.cities, 
            request.branches, request.categories, request.payment_methods, 
            request.customer_levels
        )
        
        result = calculate_pair_correlation(data, request.variable_x, request.variable_y)
        return JSONResponse(content=result)
    except Exception as e:
        print(f"[ERROR] /api/correlation 失败: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/export/chart/{chart_type}")
async def export_chart_api(
    chart_type: str,
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    cities: Optional[List[str]] = Query(None),
    branches: Optional[List[str]] = Query(None),
    categories: Optional[List[str]] = Query(None),
    payment_methods: Optional[List[str]] = Query(None),
    customer_levels: Optional[List[str]] = Query(None)
):
    valid_chart_types = ['monthly_trend', 'category_analysis', 'top_products', 
                          'city_analysis', 'customer_analysis', 'correlation_heatmap']
    
    if chart_type not in valid_chart_types:
        raise HTTPException(status_code=400, detail=f"无效的图表类型: {chart_type}")
    
    data = filter_data(
        start_date, end_date, cities, branches, categories, payment_methods, customer_levels
    )
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'{chart_type}_{timestamp}.png'
    
    filepath = export_chart(data, chart_type, filename)
    
    return FileResponse(
        filepath,
        media_type='image/png',
        filename=filename
    )

@app.get("/api/export/data/{format}")
async def export_data_api(
    format: str,
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    cities: Optional[List[str]] = Query(None),
    branches: Optional[List[str]] = Query(None),
    categories: Optional[List[str]] = Query(None),
    payment_methods: Optional[List[str]] = Query(None),
    customer_levels: Optional[List[str]] = Query(None)
):
    if format not in ['csv', 'excel']:
        raise HTTPException(status_code=400, detail=f"无效的导出格式: {format}")
    
    data = filter_data(
        start_date, end_date, cities, branches, categories, payment_methods, customer_levels
    )
    
    filepath = export_data(data, format)
    
    media_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' if format == 'excel' else 'text/csv'
    ext = 'xlsx' if format == 'excel' else 'csv'
    
    return FileResponse(
        filepath,
        media_type=media_type,
        filename=os.path.basename(filepath)
    )

@app.get("/api/export/report")
async def export_report_api(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    cities: Optional[List[str]] = Query(None),
    branches: Optional[List[str]] = Query(None),
    categories: Optional[List[str]] = Query(None),
    payment_methods: Optional[List[str]] = Query(None),
    customer_levels: Optional[List[str]] = Query(None)
):
    data = filter_data(
        start_date, end_date, cities, branches, categories, payment_methods, customer_levels
    )
    
    filepath = generate_pdf_report(data)
    
    return FileResponse(
        filepath,
        media_type='application/pdf',
        filename=os.path.basename(filepath)
    )

if __name__ == "__main__":
    import uvicorn
    print("="*80)
    print("零售销售数据分析仪表板")
    print("="*80)
    
    try:
        load_data()
        print(f"数据加载完成: {len(df)} 条记录")
        print(f"访问地址: http://localhost:8000")
        print("="*80)
    except Exception as e:
        print(f"启动时数据加载失败: {e}")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
