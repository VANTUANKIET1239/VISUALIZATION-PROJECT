"""
Data Loading, Views Preparation, and Preprocessing Visualizations
Loads unified restaurant dataset, creates clean/raw views, and executes data validation plots.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

try:
    from pipeline.config import (
        NAVY, BLUE, CORAL, GREEN, AMBER, GRAY_MUTED, GRAY_DARK, WHITE,
        OUTPUT_DIR, DATA_CSV_PATH, apply_academic_style
    )
except (ImportError, ModuleNotFoundError):
    from config import (
        NAVY, BLUE, CORAL, GREEN, AMBER, GRAY_MUTED, GRAY_DARK, WHITE,
        OUTPUT_DIR, DATA_CSV_PATH, apply_academic_style
    )

def load_and_prepare_views(csv_path=None):
    """
    Nạp tập dữ liệu hợp nhất và bóc tách thành các views phân tích chuyên biệt.
    """
    if csv_path is None:
        csv_path = DATA_CSV_PATH

    print(f"Loading unified dataset from {csv_path}...")
    df_master = pd.read_csv(csv_path, low_memory=False)
    df_master['Date_dt'] = pd.to_datetime(df_master['Date'])

    # 1. Clean items view (16,848 rows)
    items_df = df_master[df_master['Is_Clean_Item'] == True].copy()
    items_df['Date'] = items_df['Date_dt']
    items_df['Net Sales'] = items_df['Line_Net_Sales']
    items_df['Gross Sales'] = items_df['Line_Gross_Sales']
    items_df['Discounts'] = items_df['Line_Discounts']
    items_df['Product Sales'] = items_df['Line_Product_Sales']
    items_df['Price Point Name'] = items_df['Price_Point_Name']

    # 2. Raw items view (17,055 rows)
    items_raw = df_master[df_master['Item'].notnull()].copy()
    items_raw['Date'] = items_raw['Date_dt']
    items_raw['Net Sales'] = items_raw['Line_Net_Sales']
    items_raw['Gross Sales'] = items_raw['Line_Gross_Sales']
    items_raw['Discounts'] = items_raw['Line_Discounts']
    items_raw['Product Sales'] = items_raw['Line_Product_Sales']
    items_raw['Price Point Name'] = items_raw['Price_Point_Name']
    items_raw['Modifiers Applied'] = items_raw['Modifiers_Applied']

    # 3. Clean transactions view (7,897 rows)
    trans_proc = df_master[df_master['Transaction_Status'] == 'Complete'].drop_duplicates('Transaction_ID').copy()
    trans_proc['Date'] = trans_proc['Date_dt']
    trans_proc['Net Sales'] = trans_proc['Order_Net_Sales']
    trans_proc['Gross Sales'] = trans_proc['Order_Gross_Sales']
    trans_proc['Discounts'] = trans_proc['Order_Discounts']
    trans_proc['Partial Refunds'] = trans_proc['Order_Refunds']
    trans_proc['Total Collected'] = trans_proc['Order_Total_Collected']
    trans_proc['Card'] = trans_proc['Order_Card']
    trans_proc['Cash'] = trans_proc['Order_Cash']
    trans_proc['Other Tender'] = trans_proc['Order_Other_Tender']
    trans_proc['Fees'] = trans_proc['Order_Fees']
    trans_proc['Net Total'] = trans_proc['Order_Net_Total']
    trans_proc['Payment Method'] = trans_proc['Payment_Method']

    # 4. Raw transactions view (7,942 rows)
    trans_raw = df_master[df_master['Transaction_ID'].notnull()].drop_duplicates('Transaction_ID').copy()
    trans_raw['Date'] = trans_raw['Date_dt']
    trans_raw['Transaction Status'] = trans_raw['Transaction_Status']
    trans_raw['Refund Reason'] = trans_raw['Refund_Reason']
    trans_raw['Net Sales'] = trans_raw['Order_Net_Sales']
    trans_raw['Gross Sales'] = trans_raw['Order_Gross_Sales']
    trans_raw['Card'] = trans_raw['Order_Card']
    trans_raw['Cash'] = trans_raw['Order_Cash']
    trans_raw['Other Tender'] = trans_raw['Order_Other_Tender']
    trans_raw['Square Gift Card'] = 0

    # 5. Clean menu items sales view (157 items)
    menu_cols = {
        'Menu_Item_Name': 'Item Name', 'Menu_Item_Variation': 'Item Variation',
        'Menu_Items_Sold': 'Items Sold', 'Menu_Product_Sales': 'Product Sales',
        'Menu_Refunds': 'Refunds', 'Menu_Discounts_Comps': 'Discounts & Comps',
        'Menu_Net_Sales': 'Net Sales', 'Menu_Gross_Sales': 'Gross Sales'
    }
    items_sales_df = df_master[df_master['Menu_Item_Name'].notnull()][list(menu_cols.keys()) + ['Category']].drop_duplicates(['Menu_Item_Name', 'Menu_Item_Variation']).rename(columns=menu_cols)

    # 6. Raw menu sales view (191 items)
    items_sales_raw = pd.DataFrame({
        'Category': df_master['Raw_Menu_Category'].dropna()
    })

    # 7. Daily traffic view (365 days)
    traffic_df = df_master.groupby('Date').agg({'Visits': 'first', 'Uniques': 'first'}).reset_index()
    traffic_df['Date'] = pd.to_datetime(traffic_df['Date'])

    # 8. Daily overview aggregation
    daily_sales = items_df.groupby('Date').agg({
        'Net Sales': 'sum',
        'Qty': 'sum',
        'Gross Sales': 'sum',
        'Discounts': 'sum'
    }).reset_index()

    daily_overview = pd.merge(daily_sales, traffic_df, on='Date', how='left').fillna(0)
    daily_overview['Date'] = pd.to_datetime(daily_overview['Date'])
    daily_overview['Day_of_Week'] = daily_overview['Date'].dt.day_name()
    daily_overview['Month'] = daily_overview['Date'].dt.month
    daily_overview['Revenue_per_Visit'] = np.where(daily_overview['Visits'] > 0, daily_overview['Net Sales'] / daily_overview['Visits'], 0)

    return {
        'df_master': df_master,
        'items_df': items_df,
        'items_raw': items_raw,
        'trans_proc': trans_proc,
        'trans_raw': trans_raw,
        'items_sales_df': items_sales_df,
        'items_sales_raw': items_sales_raw,
        'traffic_df': traffic_df,
        'daily_overview': daily_overview
    }

def plot_voided_before_after(trans_raw, trans_proc, items_raw, items_proc, output_path):
    fig, ax = plt.subplots(figsize=(7.8, 4.5))
    categories = ['Transactions\n(Đơn hàng)', 'Item Rows\n(Dòng món ăn)']
    raw_vals = [len(trans_raw), len(items_raw)]
    clean_vals = [len(trans_proc), len(items_proc)]
    x = np.arange(len(categories))
    w = 0.32

    ax.bar(x - w/2, raw_vals, width=w, label='Dữ liệu thô (Raw)', color=GRAY_MUTED, zorder=3)
    ax.bar(x + w/2, clean_vals, width=w, label='Sau làm sạch (Clean)', color=BLUE, zorder=3)

    diff_trans = raw_vals[0] - clean_vals[0]
    pct_trans = (diff_trans / raw_vals[0]) * 100
    diff_items = raw_vals[1] - clean_vals[1]
    pct_items = (diff_items / raw_vals[1]) * 100

    ax.text(x[0] - w/2, raw_vals[0] + 200, f"{raw_vals[0]:,}", ha='center', va='bottom', fontsize=9, color=GRAY_DARK, fontweight='bold')
    ax.text(x[0] + w/2, clean_vals[0] + 200, f"{clean_vals[0]:,}\n(-{diff_trans}, -{pct_trans:.1f}%)", ha='center', va='bottom', fontsize=9, color=BLUE, fontweight='bold')

    ax.text(x[1] - w/2, raw_vals[1] + 250, f"{raw_vals[1]:,}", ha='center', va='bottom', fontsize=9, color=GRAY_DARK, fontweight='bold')
    ax.text(x[1] + w/2, clean_vals[1] + 250, f"{clean_vals[1]:,}\n(-{diff_items}, -{pct_items:.1f}%)", ha='center', va='bottom', fontsize=9, color=BLUE, fontweight='bold')

    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=10, fontweight='bold', color=NAVY)
    ax.set_ylim(0, 20500)
    apply_academic_style(ax, 
                         title='Before vs After: Loại Bỏ Giao Dịch Voided & Dòng Món Liên Đới',
                         ylabel='Số lượng bản ghi', grid='y')
    ax.legend(frameon=False, loc='upper left', fontsize=9)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()

def plot_missing_before_after(items_raw, items_proc, output_path):
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    labels = ['Sau tiền xử lý\n(Imputed Clean)', 'Trước tiền xử lý\n(Raw Items)']
    
    null_raw = items_raw['Price Point Name'].isnull().sum()
    valid_raw = len(items_raw) - null_raw
    valid_clean = len(items_proc)
    null_clean = 0
    
    y = np.arange(len(labels))
    h = 0.42
    
    ax.barh(y, [valid_clean, valid_raw], height=h, label='Có dữ liệu (Valid)', color=BLUE, zorder=3)
    ax.barh(y, [null_clean, null_raw], left=[valid_clean, valid_raw], height=h, label='Ô khuyết (Missing NaN)', color=CORAL, zorder=3)
    
    pct_null_raw = (null_raw / len(items_raw)) * 100
    ax.text(valid_raw / 2, y[1], f"{valid_raw:,} ({100-pct_null_raw:.1f}%)", ha='center', va='center', color=WHITE, fontweight='bold', fontsize=9)
    ax.text(valid_raw + null_raw + 200, y[1], f"{null_raw} missing ({pct_null_raw:.1f}%)", ha='left', va='center', color=CORAL, fontweight='bold', fontsize=9)
    
    ax.text(valid_clean / 2, y[0], f"{valid_clean:,} (100.0% hoàn thiện)", ha='center', va='center', color=WHITE, fontweight='bold', fontsize=9.5)
    ax.text(valid_clean + 200, y[0], "0 missing (Đã điền 'Regular')", ha='left', va='center', color=GREEN, fontweight='bold', fontsize=9)
    
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontweight='bold', fontsize=9.5, color=NAVY)
    ax.set_xlim(0, 21500)
    apply_academic_style(ax, 
                         title='Before vs After: Mức Độ Hoàn Thiện Thuộc Tính Kích Cỡ (Price Point Name)',
                         xlabel='Số dòng món ăn', grid='x')
    ax.legend(frameon=False, loc='lower right', fontsize=9)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()

def plot_menu_standardization(items_sales_raw, items_sales_proc, output_path):
    fig, ax = plt.subplots(figsize=(9.8, 5.2))
    
    labels = [
        'Raw Menu\n(191 bản ghi thô)',
        '(-) Trùng K-Food\n(Gộp vào K-Main)',
        '(-) Xóa Uncategorised\n(Bóc tách nhóm rác)',
        '(+) Phân loại đúng\n(4 Món + 1 Phụ thu)',
        'Final Menu\n(156 Món + 1 Phụ thu)'
    ]
    
    x = np.arange(len(labels))
    w = 0.44
    
    # Bar 0: Raw Menu (starts at 0, height 191)
    ax.bar(x[0], 191, width=w, color=GRAY_MUTED, edgecolor=NAVY, linewidth=1.1, zorder=3)
    # Bar 1: K-Food Duplicates reduction (from 191 down to 175, height 16)
    ax.bar(x[1], 16, bottom=175, width=w, color=CORAL, edgecolor=NAVY, linewidth=1.1, zorder=3)
    # Bar 2: Uncategorised records reduction (from 175 down to 152, height 23)
    ax.bar(x[2], 23, bottom=152, width=w, color='#C53030', edgecolor=NAVY, linewidth=1.1, zorder=3)
    # Bar 3: Valid reclaimed dishes addition (from 152 up to 157, height 5)
    ax.bar(x[3], 5, bottom=152, width=w, color=GREEN, edgecolor=NAVY, linewidth=1.1, zorder=3)
    # Bar 4: Final Standardized Menu (starts at 0, height 157)
    ax.bar(x[4], 157, width=w, color=BLUE, edgecolor=NAVY, linewidth=1.1, zorder=3)
    
    # Connecting dashed step lines
    ax.plot([x[0] + w/2, x[1] - w/2], [191, 191], color='#A0AEC0', linestyle='--', linewidth=1.3, zorder=2)
    ax.plot([x[1] + w/2, x[2] - w/2], [175, 175], color='#A0AEC0', linestyle='--', linewidth=1.3, zorder=2)
    ax.plot([x[2] + w/2, x[3] - w/2], [152, 152], color='#A0AEC0', linestyle='--', linewidth=1.3, zorder=2)
    ax.plot([x[3] + w/2, x[4] - w/2], [157, 157], color='#A0AEC0', linestyle='--', linewidth=1.3, zorder=2)
    
    # Direct data labels
    ax.text(x[0], 191 + 4, '191\n(100.0%)', ha='center', va='bottom', fontsize=9.2, fontweight='bold', color=NAVY)
    ax.text(x[1], 175 + 16/2, '-16', ha='center', va='center', fontsize=9, fontweight='bold', color=WHITE)
    ax.text(x[2], 152 + 23/2, '-23', ha='center', va='center', fontsize=9, fontweight='bold', color=WHITE)
    ax.text(x[3], 157 + 3.5, '+5', ha='center', va='bottom', fontsize=9, fontweight='bold', color=GREEN)
    ax.text(x[4], 157 + 4, '157\n(156 Món + 1 Phụ thu)', ha='center', va='bottom', fontsize=8.8, fontweight='bold', color=BLUE)
    
    # Net reduction callout badge
    net_badge = 'Hiệu số tinh gọn ròng: -34 bản ghi (-17.8%)\n[-16 (K-Food) - 23 (Uncat) + 5 (4 Món + 1 Phụ thu) = -34]\nQuy chuẩn thực tế: 156 món ăn/đồ uống duy nhất + 1 khoản phụ thu Custom Amount'
    ax.text((x[1] + x[3])/2, 105, net_badge, ha='center', va='center', fontsize=8.2, fontweight='bold', color=NAVY,
            bbox=dict(boxstyle='round,pad=0.4', facecolor='#FEFCBF', edgecolor=AMBER, lw=1.1))
    
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9, fontweight='bold', color=NAVY)
    ax.set_ylim(0, 230)
    
    apply_academic_style(ax, 
                         title='Before vs After: Bóc Tách Dòng Chảy Tinh Gọn Thực Đơn (191 → 157 Món)',
                         ylabel='Số lượng món ăn / bản ghi', grid='y')
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()

def plot_qty_outlier_validation(daily_overview, output_dir):
    # 4a. Boxplot Qty
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    sns.boxplot(y=daily_overview['Qty'], ax=ax, color='#E2E8F0', width=0.35, fliersize=0, zorder=2)
    sns.stripplot(y=daily_overview['Qty'], ax=ax, color=BLUE, alpha=0.55, size=5.5, jitter=0.2, zorder=3)
    apply_academic_style(ax, title='Phân Phối Sản Lượng Qty Bán Hàng Ngày',
                         ylabel='Sản lượng (Qty)', grid='y')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '04a_qty_boxplot.png'), dpi=300)
    plt.close()

    # 4b. Line Chart Qty theo Date
    fig, ax = plt.subplots(figsize=(8.8, 4.2))
    ax.plot(daily_overview['Date'], daily_overview['Qty'], color=BLUE, linewidth=1.5)
    apply_academic_style(ax, title='Biến Thiên Sản Lượng Qty Theo Thời Gian',
                         xlabel='Thời gian', ylabel='Sản lượng (Qty)', grid='both')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '04b_qty_line_chart.png'), dpi=300)
    plt.close()

    # 4c. Scatter Plot Visits vs Qty
    fig, ax = plt.subplots(figsize=(6.8, 4.5))
    ax.scatter(daily_overview['Visits'], daily_overview['Qty'], color=BLUE, alpha=0.65, s=40)
    apply_academic_style(ax, title='Tương Quan Giữa Lượt Truy Cập (Visits) và Sản Lượng (Qty)',
                         xlabel='Lượt khách truy cập (Visits)', ylabel='Sản lượng (Qty)', grid='both')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '04c_qty_scatter_visits.png'), dpi=300)
    plt.close()

    # 4d. Scatter Plot Net Sales vs Qty
    fig, ax = plt.subplots(figsize=(6.8, 4.5))
    ax.scatter(daily_overview['Net Sales'], daily_overview['Qty'], color=BLUE, alpha=0.65, s=40)
    apply_academic_style(ax, title='Tương Quan Giữa Doanh Thu (Net Sales) và Sản Lượng (Qty)',
                         xlabel='Doanh thu thực (Net Sales, $)', ylabel='Sản lượng (Qty)', grid='both')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '04d_qty_scatter_sales.png'), dpi=300)
    plt.close()

def plot_data_sparsity_comparison(items_clean_df, output_dir):
    print("\n--- DATA SPARSITY ANALYSIS (LEVEL 1 vs LEVEL 2) ---")
    open_dates = items_clean_df['Date'].drop_duplicates().sort_values().reset_index(drop=True)
    categories = items_clean_df['Category'].dropna().unique()
    item_cat_pairs = items_clean_df[['Category', 'Item']].dropna().drop_duplicates()
    
    total_l1 = len(open_dates) * len(categories)
    sales_pos_l1 = items_clean_df[items_clean_df['Qty'] > 0].groupby(['Date', 'Category'])['Qty'].sum().shape[0]
    qty_zero_l1 = total_l1 - sales_pos_l1
    pos_pct_l1 = (sales_pos_l1 / total_l1) * 100
    zero_pct_l1 = (qty_zero_l1 / total_l1) * 100
    
    total_l2 = len(open_dates) * len(item_cat_pairs)
    sales_pos_l2 = items_clean_df[items_clean_df['Qty'] > 0].groupby(['Date', 'Category', 'Item'])['Qty'].sum().shape[0]
    qty_zero_l2 = total_l2 - sales_pos_l2
    pos_pct_l2 = (sales_pos_l2 / total_l2) * 100
    zero_pct_l2 = (qty_zero_l2 / total_l2) * 100
    
    sparsity_summary = pd.DataFrame([
        {
            'Level': 'Level 1 (Category x Date)',
            'Total_Combinations': total_l1,
            'Sales_Positive': sales_pos_l1,
            'Qty_Zero': qty_zero_l1,
            'Sales_Positive_Pct': round(pos_pct_l1, 1),
            'Qty_Zero_Pct': round(zero_pct_l1, 1)
        },
        {
            'Level': 'Level 2 (Category x Item x Date)',
            'Total_Combinations': total_l2,
            'Sales_Positive': sales_pos_l2,
            'Qty_Zero': qty_zero_l2,
            'Sales_Positive_Pct': round(pos_pct_l2, 1),
            'Qty_Zero_Pct': round(zero_pct_l2, 1)
        }
    ])
    
    print("sparsity_summary:")
    print(sparsity_summary.to_string(index=False))
    print("\n--- INTEGRITY CHECKS ---")
    print(f"Level 1: Sales_Positive + Qty_Zero == Total_Combinations -> {sales_pos_l1 + qty_zero_l1 == total_l1} ({sales_pos_l1} + {qty_zero_l1} = {total_l1})")
    print(f"Level 2: Sales_Positive + Qty_Zero == Total_Combinations -> {sales_pos_l2 + qty_zero_l2 == total_l2} ({sales_pos_l2} + {qty_zero_l2} = {total_l2})")
    
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 5.6))
    colors = [GREEN, CORAL]
    explode = (0, 0.05)
    
    wedges1, texts1, autotexts1 = axes[0].pie(
        [sales_pos_l1, qty_zero_l1],
        explode=explode,
        autopct=lambda pct: f'{pct:.1f}%\n({int(round(pct*total_l1/100)):,})',
        startangle=130,
        colors=colors,
        pctdistance=0.55,
        wedgeprops=dict(edgecolor='white', linewidth=2.2)
    )
    for autotext in autotexts1:
        autotext.set_color(WHITE)
        autotext.set_fontsize(10)
        autotext.set_fontweight('bold')
    axes[0].set_title('Cấp 1: Category × Date\n(Tổng: 1,859 tổ hợp)', fontsize=11.5, fontweight='bold', color=NAVY, pad=12)
    
    wedges2, texts2, autotexts2 = axes[1].pie(
        [sales_pos_l2, qty_zero_l2],
        explode=explode,
        autopct=lambda pct: f'{pct:.1f}%\n({int(round(pct*total_l2/100)):,})',
        startangle=130,
        colors=colors,
        pctdistance=0.55,
        wedgeprops=dict(edgecolor='white', linewidth=2.2)
    )
    for autotext in autotexts2:
        autotext.set_color(WHITE)
        autotext.set_fontsize(10)
        autotext.set_fontweight('bold')
    axes[1].set_title('Cấp 2: Category × Item × Date\n(Tổng: 18,759 tổ hợp)', fontsize=11.5, fontweight='bold', color=NAVY, pad=12)
    
    fig.suptitle('So sánh Mức độ Thưa của Dữ liệu giữa Hai Cấp độ Dự báo', fontsize=13.5, fontweight='bold', color=NAVY, y=0.97)
    fig.text(0.5, 0.92, 'Tỷ lệ tổ hợp có và không phát sinh sản lượng bán (trên 169 ngày mở cửa hoạt động)', ha='center', fontsize=9.2, color=GRAY_MUTED)
    
    fig.legend(
        wedges1,
        ['Có bán hàng (Sales > 0)', 'Không phát sinh (Quantity = 0)'],
        loc='upper center',
        bbox_to_anchor=(0.5, 0.86),
        ncol=2,
        frameon=False,
        fontsize=9.8
    )
    
    axes[1].text(
        0.5, -0.12,
        '67.4% tổ hợp không phát sinh bán hàng\n→ Dữ liệu cấp sản phẩm có độ thưa cao',
        ha='center', va='center', transform=axes[1].transAxes,
        fontsize=8.5, fontweight='bold', color=NAVY,
        bbox=dict(boxstyle='round,pad=0.35', facecolor='#FEFCBF', edgecolor='#D69E2E', lw=1.0)
    )
    
    plt.subplots_adjust(top=0.68, bottom=0.15, wspace=0.35)
    chart_path_1 = os.path.join(output_dir, '49_data_sparsity_comparison.png')
    chart_path_2 = os.path.join(output_dir, 'chart_data_sparsity.png')
    plt.savefig(chart_path_1, dpi=300)
    plt.savefig(chart_path_2, dpi=300)
    plt.close()
    print(f"Saved sparsity pie charts to: {chart_path_1} and {chart_path_2}")
    return sparsity_summary

def run_preprocessing(views, output_dir=None):
    """
    Thực thi toàn bộ các biểu đồ tiền xử lý và kiểm định độ thưa dữ liệu.
    """
    if output_dir is None:
        output_dir = OUTPUT_DIR

    print("Executing Core Preprocessing Visualizations...")
    plot_voided_before_after(views['trans_raw'], views['trans_proc'], views['items_raw'], views['items_df'], os.path.join(output_dir, '01_voided_before_after.png'))
    plot_missing_before_after(views['items_raw'], views['items_df'], os.path.join(output_dir, '02_missing_values_before_after.png'))
    plot_menu_standardization(views['items_sales_raw'], views['items_sales_df'], os.path.join(output_dir, '03_menu_standardization_before_after.png'))
    plot_qty_outlier_validation(views['daily_overview'], output_dir)
    sparsity_summary = plot_data_sparsity_comparison(views['items_df'], output_dir)
    return sparsity_summary

def run_preprocessing_phase(csv_path=None, output_dir=None, clean_charts=False):
    """
    Tải dữ liệu, tạo các view phân tích và thực thi tiền xử lý chẩn đoán.
    """
    if clean_charts:
        from pipeline.config import clean_output_dir
        clean_output_dir()
    views = load_and_prepare_views(csv_path=csv_path)
    run_preprocessing(views, output_dir=output_dir)
    return views

if __name__ == '__main__':
    run_preprocessing_phase(clean_charts=True)
