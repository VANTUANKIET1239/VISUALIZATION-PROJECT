import os
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Color palette
NAVY = '#1A365D'
BLUE = '#2B6CB0'

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, 'Data', 'unified_restaurant_data.csv')
CHARTS_DIR = os.path.join(BASE_DIR, 'pipeline', 'charts')
os.makedirs(CHARTS_DIR, exist_ok=True)

# 1. Load Data
df = pd.read_csv(DATA_PATH, low_memory=False)
clean_items = df[df['Is_Clean_Item'] == True].copy()
clean_items['Date'] = pd.to_datetime(clean_items['Date'])

daily = clean_items.groupby('Date').agg({
    'Qty': 'sum',
    'Line_Net_Sales': 'sum'
}).rename(columns={'Line_Net_Sales': 'Net_Sales'}).reset_index()

traffic = df.groupby('Date').agg({'Visits': 'first'}).reset_index()
traffic['Date'] = pd.to_datetime(traffic['Date'])

daily = pd.merge(daily, traffic, on='Date', how='left').fillna({'Visits': 0})
daily = daily.sort_values('Date').reset_index(drop=True)

# 2. IQR Calculation
q1 = daily['Qty'].quantile(0.25)
q3 = daily['Qty'].quantile(0.75)
iqr = q3 - q1
lower_bound = q1 - 1.5 * iqr
upper_bound = q3 + 1.5 * iqr

daily['IQR_Outlier'] = (daily['Qty'] < lower_bound) | (daily['Qty'] > upper_bound)

print("=== KẾT QUẢ THỐNG KÊ IQR BIẾN MỤC TIÊU QTY ===")
print(f"Tổng số ngày quan sát: {len(daily)}")
print(f"Q1 (25th percentile): {q1:.2f}")
print(f"Median (50th percentile): {daily['Qty'].median():.2f}")
print(f"Q3 (75th percentile): {q3:.2f}")
print(f"IQR (Q3 - Q1): {iqr:.2f}")
print(f"Ngưỡng dưới (Q1 - 1.5*IQR): {lower_bound:.2f}")
print(f"Ngưỡng trên (Q3 + 1.5*IQR): {upper_bound:.2f}")
print(f"Số ngày ngoại lệ: {daily['IQR_Outlier'].sum()}")

outliers = daily[daily['IQR_Outlier']].copy()
print("\n=== BẢNG CÁC NGÀY CÓ QTY VƯỢT IQR ===")
table_df = outliers[['Date', 'Qty', 'Visits', 'Net_Sales', 'IQR_Outlier']].copy()
table_df['Date'] = table_df['Date'].dt.strftime('%Y-%m-%d')
print(table_df.to_string(index=False))

# 3. Tách thành từng biểu đồ riêng biệt, thiết kế đơn giản, không chú thích rườm rà

# --- Biểu đồ 1: Boxplot Qty (kèm các điểm dữ liệu cá thể) ---
fig1, ax1 = plt.subplots(figsize=(6.5, 4.5))
sns.boxplot(y=daily['Qty'], ax=ax1, color='#E2E8F0', width=0.35, fliersize=0, zorder=2)
sns.stripplot(y=daily['Qty'], ax=ax1, color=BLUE, alpha=0.55, size=5.5, jitter=0.2, zorder=3)
ax1.set_title('Phân Phối Sản Lượng Qty Bán Hàng Ngày', fontsize=11, fontweight='bold', color=NAVY)
ax1.set_ylabel('Sản lượng (Qty)', fontsize=10)
ax1.grid(axis='y', linestyle='--', alpha=0.5)
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)
plt.tight_layout()
p1 = os.path.join(CHARTS_DIR, '04a_qty_boxplot.png')
plt.savefig(p1, dpi=300)
plt.savefig(os.path.join(CHARTS_DIR, 'qty_boxplot.png'), dpi=300)
plt.close()
print(f"Đã lưu: {p1}")

# --- Biểu đồ 2: Line Chart Qty theo Date ---
fig2, ax2 = plt.subplots(figsize=(8.8, 4.2))
ax2.plot(daily['Date'], daily['Qty'], color=BLUE, linewidth=1.5)
ax2.set_title('Biến Thiên Sản Lượng Qty Theo Thời Gian', fontsize=11, fontweight='bold', color=NAVY)
ax2.set_xlabel('Thời gian', fontsize=10)
ax2.set_ylabel('Sản lượng (Qty)', fontsize=10)
ax2.grid(True, linestyle='--', alpha=0.5)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)
plt.tight_layout()
p2 = os.path.join(CHARTS_DIR, '04b_qty_line_chart.png')
plt.savefig(p2, dpi=300)
plt.savefig(os.path.join(CHARTS_DIR, 'qty_line_chart.png'), dpi=300)
plt.close()
print(f"Đã lưu: {p2}")

# --- Biểu đồ 3: Scatter Plot Visits vs Qty ---
fig3, ax3 = plt.subplots(figsize=(6.8, 4.5))
ax3.scatter(daily['Visits'], daily['Qty'], color=BLUE, alpha=0.65, s=40)
ax3.set_title('Tương Quan Giữa Lượt Truy Cập (Visits) và Sản Lượng (Qty)', fontsize=11, fontweight='bold', color=NAVY)
ax3.set_xlabel('Lượt khách truy cập (Visits)', fontsize=10)
ax3.set_ylabel('Sản lượng (Qty)', fontsize=10)
ax3.grid(True, linestyle='--', alpha=0.5)
ax3.spines['top'].set_visible(False)
ax3.spines['right'].set_visible(False)
plt.tight_layout()
p3 = os.path.join(CHARTS_DIR, '04c_qty_scatter_visits.png')
plt.savefig(p3, dpi=300)
plt.savefig(os.path.join(CHARTS_DIR, 'qty_scatter_visits.png'), dpi=300)
plt.close()
print(f"Đã lưu: {p3}")

# --- Biểu đồ 4: Scatter Plot Net Sales vs Qty ---
fig4, ax4 = plt.subplots(figsize=(6.8, 4.5))
ax4.scatter(daily['Net_Sales'], daily['Qty'], color=BLUE, alpha=0.65, s=40)
ax4.set_title('Tương Quan Giữa Doanh Thu (Net Sales) và Sản Lượng (Qty)', fontsize=11, fontweight='bold', color=NAVY)
ax4.set_xlabel('Doanh thu thực (Net Sales, $)', fontsize=10)
ax4.set_ylabel('Sản lượng (Qty)', fontsize=10)
ax4.grid(True, linestyle='--', alpha=0.5)
ax4.spines['top'].set_visible(False)
ax4.spines['right'].set_visible(False)
plt.tight_layout()
p4 = os.path.join(CHARTS_DIR, '04d_qty_scatter_sales.png')
plt.savefig(p4, dpi=300)
plt.savefig(os.path.join(CHARTS_DIR, 'qty_scatter_sales.png'), dpi=300)
plt.close()
print(f"Đã lưu: {p4}")

print("\nHoàn tất tạo 4 biểu đồ riêng biệt, thiết kế chuẩn mực và sạch sẽ.")
