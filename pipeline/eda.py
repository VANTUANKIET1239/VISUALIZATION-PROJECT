"""
EDA Module: Exploratory and Descriptive Data Analysis Charts
Generates:
- Phase 1 (Descriptive & Channel): Charts 04, 05, 06, 07, 08, 09a/09, 09b, 26, 27, 28, 29, 30
- Phase 2 (Exploratory): Charts 10, 11, 12, 13, 14, 15
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import seaborn as sns

try:
    from pipeline.config import (
        OUTPUT_DIR, NAVY, BLUE, LIGHT_BLUE, CORAL, AMBER, GREEN,
        TEAL, PURPLE, PINK, GRAY_DARK, GRAY_MUTED, GRAY_BG, WHITE,
        CATEGORY_COLORS, set_chart_title
    )
except (ImportError, ModuleNotFoundError):
    from config import (
        OUTPUT_DIR, NAVY, BLUE, LIGHT_BLUE, CORAL, AMBER, GREEN,
        TEAL, PURPLE, PINK, GRAY_DARK, GRAY_MUTED, GRAY_BG, WHITE,
        CATEGORY_COLORS, set_chart_title
    )


def run_eda_phase(views):
    """
    Executes all Phase 1 and Phase 2 Exploratory and Descriptive charts.
    
    Parameters:
        views (dict): Dictionary containing loaded dataframes:
            'items_df', 'items_raw', 'trans_proc', 'trans_raw',
            'items_sales_df', 'items_sales_raw', 'traffic_df', 'daily_overview'
    """
    items_df = views['items_df']
    items_raw = views['items_raw']
    trans_proc = views['trans_proc']
    trans_raw = views['trans_raw']
    items_sales_df = views['items_sales_df']
    traffic_df = views['traffic_df']
    daily_overview = views['daily_overview']
    dow_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

    print("Phase 1: Descriptive & Channel Exploration Charts...")

    # ---------------------------------------------------------
    # Chart 04: Monthly DOW Sales Trend (Tháng 10/2023 - Tháng Cao điểm)
    # ---------------------------------------------------------
    oct_data = daily_overview[(daily_overview['Date'] >= '2023-10-01') & (daily_overview['Date'] <= '2023-10-31')].copy()
    oct_data['Day'] = oct_data['Date'].dt.day
    oct_data['Day_of_Week_Short'] = oct_data['Date'].dt.strftime('%a')

    fig, ax = plt.subplots(figsize=(12, 4.5))
    bars = ax.bar(oct_data['Day'], oct_data['Net Sales'], color=[CORAL if d in ['Fri', 'Sat'] else BLUE for d in oct_data['Day_of_Week_Short']], width=0.65)
    set_chart_title(ax, "Biến động Doanh thu Theo Ngày trong Tháng Cao điểm (Tháng 10/2023)")
    ax.set_xlabel('Ngày trong Tháng 10')
    ax.set_ylabel('Doanh thu Net Sales ($)')
    ax.set_xticks(oct_data['Day'])
    ax.set_xticklabels([f"{d}\n{w}" for d, w in zip(oct_data['Day'], oct_data['Day_of_Week_Short'])], fontsize=7.5)

    max_oct = oct_data.loc[oct_data['Net Sales'].idxmax()]
    ax.annotate(f"Đỉnh ${max_oct['Net Sales']:.0f}", xy=(max_oct['Day'], max_oct['Net Sales']),
                xytext=(max_oct['Day'] - 2, max_oct['Net Sales'] + 300),
                arrowprops=dict(facecolor=CORAL, shrink=0.05, width=1.2, headwidth=4),
                fontweight='bold', fontsize=9, bbox=dict(boxstyle='round,pad=0.2', facecolor='yellow', alpha=0.6))

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '04_monthly_dow_sales_trend.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 05: Executive Sales & Traffic Trendline
    # ---------------------------------------------------------
    fig, ax1 = plt.subplots(figsize=(12, 4.6))
    color1 = NAVY
    color2 = CORAL

    line1 = ax1.plot(daily_overview['Date'], daily_overview['Net Sales'], color=color1, linewidth=1.8, label='Net Sales ($)')
    ax1.set_ylabel('Doanh thu Net Sales ($)', color=color1, fontweight='bold', fontsize=10)
    ax1.tick_params(axis='y', labelcolor=color1)

    ax2 = ax1.twinx()
    line2 = ax2.plot(daily_overview['Date'], daily_overview['Visits'], color=color2, linestyle='--', linewidth=1.3, alpha=0.75, label='Visits')
    ax2.set_ylabel('Lượt truy cập (Visits)', color=color2, fontweight='bold', fontsize=10)
    ax2.tick_params(axis='y', labelcolor=color2)

    max_sales_idx = daily_overview['Net Sales'].idxmax()
    max_date = daily_overview.loc[max_sales_idx, 'Date']
    max_val = daily_overview.loc[max_sales_idx, 'Net Sales']
    ax1.annotate(f'${max_val:.0f} (13/10/2023)', xy=(max_date, max_val), xytext=(max_date - pd.Timedelta(days=35), max_val*0.92),
                 arrowprops=dict(facecolor=CORAL, shrink=0.05, width=1.2, headwidth=5),
                 fontweight='bold', bbox=dict(boxstyle='round,pad=0.2', facecolor='yellow', alpha=0.6))

    set_chart_title(ax1, "Xu hướng Doanh thu Net Sales và Lượt khách Visits theo Thời gian")
    fig.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '05_sales_visits_executive_trend.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 06: Sorted Horizontal Bar Chart for Categories
    # ---------------------------------------------------------
    items_clean_cat = items_df[items_df['Category'] != 'Custom Amount'].copy()
    cat_sales = items_clean_cat.groupby('Category')['Net Sales'].sum().sort_values(ascending=True).reset_index()
    tot_cat_sales = cat_sales['Net Sales'].sum()

    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    bars = ax.barh(cat_sales['Category'], cat_sales['Net Sales'], color=[CATEGORY_COLORS.get(c, '#A0AEC0') for c in cat_sales['Category']], height=0.6)
    set_chart_title(ax, "Cơ cấu Doanh thu Net Sales theo Danh mục Thực đơn (10 Danh mục)")
    ax.set_xlabel('Doanh thu Net Sales ($)')

    for bar in bars:
        w = bar.get_width()
        pct = (w / tot_cat_sales) * 100
        ax.annotate(f'${w/1000:.1f}K ({pct:.1f}%)', xy=(w, bar.get_y() + bar.get_height()/2), xytext=(5, 0),
                    textcoords="offset points", ha='left', va='center', fontweight='bold', fontsize=9)

    ax.set_xlim(0, max(cat_sales['Net Sales']) * 1.18)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '06_category_donut_breakdown.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 07: Financial Breakdown Stacked Bar Chart
    # ---------------------------------------------------------
    items_sales_clean_cat = items_sales_df[items_sales_df['Category'] != 'Custom Amount'].copy()
    cat_financial = items_sales_clean_cat.groupby('Category').agg({
        'Gross Sales': 'sum',
        'Discounts & Comps': 'sum',
        'Refunds': 'sum',
        'Net Sales': 'sum'
    }).sort_values('Gross Sales', ascending=True).reset_index()

    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    y_pos = np.arange(len(cat_financial))
    ax.barh(y_pos, cat_financial['Net Sales'], color=BLUE, label='Net Sales', height=0.6)
    ax.barh(y_pos, cat_financial['Discounts & Comps'], left=cat_financial['Net Sales'], color=AMBER, label='Discounts & Comps', height=0.6)
    ax.barh(y_pos, cat_financial['Refunds'], left=cat_financial['Net Sales'] + cat_financial['Discounts & Comps'], color=CORAL, label='Refunds', height=0.6)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(cat_financial['Category'], fontweight='bold')
    ax.set_xlabel('Giá trị ($)')
    set_chart_title(ax, "Cơ cấu Tài chính: Net Sales, Chiết khấu và Hoàn tiền theo Danh mục")
    ax.legend(loc='lower right', frameon=True)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '07_financial_breakdown_stacked.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 08: Dining Option & Channel Comparison
    # ---------------------------------------------------------
    source_summary = trans_proc.groupby('Source').agg({
        'Net Sales': 'sum',
        'Date': 'count'
    }).reset_index()
    source_summary.rename(columns={'Date': 'Order_Count'}, inplace=True)
    source_summary['AOV'] = source_summary['Net Sales'] / source_summary['Order_Count']
    source_summary = source_summary[source_summary['Order_Count'] > 50].sort_values('Net Sales', ascending=False)
    tot_net_sales = source_summary['Net Sales'].sum()

    channel_colors = [BLUE, GREEN, PURPLE, AMBER, TEAL]

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))

    bars1 = axes[0].bar(source_summary['Source'], source_summary['Net Sales'], color=channel_colors[:len(source_summary)], width=0.48)
    axes[0].set_title('Tổng Doanh thu và Tỷ trọng theo Kênh (Net Sales & %)', fontweight='bold', fontsize=10.5, color=NAVY, pad=8)
    axes[0].set_ylabel('Net Sales ($)', fontweight='bold', color=NAVY)
    axes[0].set_xticks(range(len(source_summary)))
    axes[0].set_xticklabels(source_summary['Source'], rotation=15, ha='right', fontweight='bold', color=NAVY)
    axes[0].set_ylim(0, max(source_summary['Net Sales']) * 1.18)
    axes[0].grid(axis='y', linestyle='--', alpha=0.5, color='#E2E8F0')
    axes[0].spines['top'].set_visible(False)
    axes[0].spines['right'].set_visible(False)

    for bar in bars1:
        h = bar.get_height()
        pct = (h / tot_net_sales) * 100
        axes[0].annotate(f'${h/1000:.1f}K\n({pct:.1f}%)', xy=(bar.get_x() + bar.get_width()/2, h), xytext=(0, 4),
                         textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=8.8, color=NAVY)

    bars2 = axes[1].bar(source_summary['Source'], source_summary['AOV'], color=channel_colors[:len(source_summary)], width=0.48)
    axes[1].set_title('Giá trị Đơn hàng Trung bình theo Kênh (AOV)', fontweight='bold', fontsize=10.5, color=NAVY, pad=8)
    axes[1].set_ylabel('AOV ($/đơn)', fontweight='bold', color=NAVY)
    axes[1].set_xticks(range(len(source_summary)))
    axes[1].set_xticklabels(source_summary['Source'], rotation=15, ha='right', fontweight='bold', color=NAVY)
    axes[1].set_ylim(0, max(source_summary['AOV']) * 1.18)
    axes[1].grid(axis='y', linestyle='--', alpha=0.5, color='#E2E8F0')
    axes[1].spines['top'].set_visible(False)
    axes[1].spines['right'].set_visible(False)

    for bar in bars2:
        h = bar.get_height()
        axes[1].annotate(f'${h:.2f}', xy=(bar.get_x() + bar.get_width()/2, h), xytext=(0, 4),
                         textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=8.8, color=NAVY)

    fig.suptitle("So sánh Doanh thu, Tỷ trọng (%) và Giá trị Đơn hàng (AOV) giữa các Kênh Bán hàng", fontsize=12.5, fontweight='bold', color=NAVY, y=0.98)
    plt.tight_layout()
    plt.subplots_adjust(top=0.86)
    plt.savefig(os.path.join(OUTPUT_DIR, '08_dining_option_channel_comparison.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 09a / 09: Intraday Hourly Demand Pattern (Total Historical Volume)
    # ---------------------------------------------------------
    items_raw['Hour'] = pd.to_datetime(items_raw['Time'].astype(str), format='%H:%M:%S', errors='coerce').dt.hour
    hourly_qty = items_raw.groupby('Hour')['Qty'].sum().reset_index()

    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(hourly_qty['Hour'], hourly_qty['Qty'], marker='o', color=CORAL, linewidth=2.0, markersize=4.5)
    ax.fill_between(hourly_qty['Hour'], hourly_qty['Qty'], color=CORAL, alpha=0.15)
    ax.axvspan(17, 21, color=AMBER, alpha=0.2, label='Cao điểm Bữa Tối (17:00 - 21:00)')

    for _, r in hourly_qty[hourly_qty['Hour'].isin([13, 17, 18, 19, 20, 21])].iterrows():
        ax.annotate(f"{int(r['Qty']):,} món", xy=(r['Hour'], r['Qty']), xytext=(0, 6),
                    textcoords='offset points', ha='center', va='bottom', fontsize=8.5, fontweight='bold', color=NAVY)

    set_chart_title(ax, "Biểu đồ 09a: Tổng Sản Lượng Qty Tiêu Thụ Lũy Kế Toàn Lịch Sử Theo Khung Giờ")
    ax.set_xlabel('Khung giờ (Hour 10 - 23)')
    ax.set_ylabel('Tổng sản lượng lũy kế (Qty)')
    ax.set_xticks(range(10, 24))
    ax.set_xticklabels([f'{h}:00' for h in range(10, 24)])
    ax.legend(loc='upper left')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '09a_hourly_total_intraday_demand.png'), dpi=300)
    plt.savefig(os.path.join(OUTPUT_DIR, '09_hourly_intraday_demand_pattern.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 09b: Average Daily Intraday Demand Pattern
    # ---------------------------------------------------------
    items_raw_valid = items_raw[items_raw['Hour'].notnull() & (items_raw['Hour'] >= 10) & (items_raw['Hour'] <= 23)].copy()
    items_raw_valid['Hour'] = items_raw_valid['Hour'].astype(int)
    daily_hourly = items_raw_valid.groupby(['Date', 'Hour'])['Qty'].sum().reset_index()
    hourly_avg = daily_hourly.groupby('Hour')['Qty'].agg(['mean', 'std']).reset_index()

    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(hourly_avg['Hour'], hourly_avg['mean'], marker='s', color=BLUE, linewidth=2.2, markersize=5.0, label='Sản lượng trung bình / ngày (Mean Qty)')
    ax.fill_between(hourly_avg['Hour'], 
                    np.maximum(0, hourly_avg['mean'] - hourly_avg['std']), 
                    hourly_avg['mean'] + hourly_avg['std'], 
                    color=BLUE, alpha=0.15, label='Dải dao động (±1 Độ lệch chuẩn Std)')
    ax.axvspan(17, 21, color=AMBER, alpha=0.18, label='Cao điểm Bữa Tối (17:00 - 21:00)')

    for _, r in hourly_avg[hourly_avg['Hour'].isin([12, 13, 17, 18, 19, 20, 21])].iterrows():
        ax.annotate(f"{r['mean']:.1f} món", xy=(r['Hour'], r['mean']), xytext=(0, 6),
                    textcoords='offset points', ha='center', va='bottom', fontsize=8.5, fontweight='bold', color=NAVY)

    set_chart_title(ax, "Biểu đồ 09b: Sản Lượng Qty Tiêu Thụ Trung Bình Mỗi Ngày Theo Khung Giờ")
    ax.set_xlabel('Khung giờ (Hour 10 - 23)')
    ax.set_ylabel('Sản lượng trung bình hàng ngày (Qty / ngày)')
    ax.set_xticks(range(10, 24))
    ax.set_xticklabels([f'{h}:00' for h in range(10, 24)])
    ax.set_ylim(0, (hourly_avg['mean'] + hourly_avg['std']).max() * 1.15)
    ax.legend(loc='upper left')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '09b_hourly_average_intraday_demand.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 26: Top 8 Modifiers
    # ---------------------------------------------------------
    modifiers = items_raw['Modifiers Applied'].dropna().str.split(', ').explode()
    mod_counts = modifiers.value_counts().head(8).reset_index()
    mod_counts.columns = ['Modifier', 'Count']

    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.barh(mod_counts['Modifier'][::-1], mod_counts['Count'][::-1], color=PINK, height=0.55)
    set_chart_title(ax, "Top 8 Vị Sốt và Món Thêm (Modifiers) Được Gọi Nhiều Nhất")
    ax.set_xlabel('Tần số xuất hiện (Lượt)')

    for bar in bars:
        w = bar.get_width()
        ax.annotate(f'{int(w)}', xy=(w, bar.get_y() + bar.get_height()/2), xytext=(5, 0),
                    textcoords="offset points", ha='left', va='center', fontweight='bold', fontsize=9)

    ax.set_xlim(0, max(mod_counts['Count']) * 1.15)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '26_flavor_modifier_preference.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 27: Top 5 Refund Reasons & Hourly Stacked Distribution
    # ---------------------------------------------------------
    REASON_COLORS = {
        'Refund via API': CORAL,
        'Cancelled Order': AMBER,
        'Returned Goods': PURPLE,
        'Accidental Charge': BLUE,
        'Sold Out': TEAL,
        'Other Reasons': '#CBD5E0'
    }

    top_5_reasons = ['Refund via API', 'Cancelled Order', 'Returned Goods', 'Accidental Charge', 'Sold Out']
    reasons_order = ['Refund via API', 'Cancelled Order', 'Returned Goods', 'Accidental Charge', 'Sold Out', 'Other Reasons']

    refund_counts_series = trans_raw['Refund Reason'].dropna().value_counts()
    top_5_counts = [refund_counts_series.get(r, 0) for r in top_5_reasons]

    trans_raw_copy = trans_raw.copy()
    trans_raw_copy['Time_dt'] = pd.to_datetime(trans_raw_copy['Time'].astype(str), format='%H:%M:%S', errors='coerce')
    trans_raw_copy['Hour'] = trans_raw_copy['Time_dt'].dt.hour
    refund_df = trans_raw_copy[trans_raw_copy['Refund Reason'].notnull()].copy()
    refund_df['Reason_Grouped'] = refund_df['Refund Reason'].apply(lambda x: x if x in top_5_reasons else 'Other Reasons')

    ct = pd.crosstab(refund_df['Hour'], refund_df['Reason_Grouped'])
    all_hours = pd.DataFrame(index=range(11, 23))
    ct_full = all_hours.join(ct).fillna(0)
    for col in reasons_order:
        if col not in ct_full.columns:
            ct_full[col] = 0
    ct_full = ct_full[reasons_order]

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.6))

    bars1 = axes[0].bar(top_5_reasons, top_5_counts, color=[REASON_COLORS[r] for r in top_5_reasons], width=0.45)
    axes[0].set_ylabel('Số đơn hoàn tiền')
    axes[0].set_xticklabels(top_5_reasons, rotation=15, ha='right', fontweight='bold', fontsize=8.5)
    axes[0].set_ylim(0, max(top_5_counts) * 1.22)

    for bar in bars1:
        h = bar.get_height()
        axes[0].annotate(f'{int(h)}', xy=(bar.get_x() + bar.get_width()/2, h), xytext=(0, 3),
                         textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=9)

    bottom = np.zeros(len(ct_full))
    x_hours = np.arange(len(ct_full))
    hour_labels = [f"{int(h)}:00" for h in ct_full.index]

    for reason in reasons_order:
        values = ct_full[reason].values
        axes[1].bar(x_hours, values, bottom=bottom, label=reason, color=REASON_COLORS[reason], width=0.55)
        bottom += values

    axes[1].set_ylabel('Số đơn hoàn tiền / hủy (Cột chồng)')
    axes[1].set_xticks(x_hours)
    axes[1].set_xticklabels(hour_labels, rotation=30, ha='right', fontsize=8.5, fontweight='bold')
    axes[1].set_ylim(0, bottom.max() * 1.25)
    axes[1].legend(loc='upper left', frameon=True, fontsize=8, ncol=2)

    for idx, total in enumerate(bottom):
        if total > 0:
            axes[1].annotate(f'{int(total)}', xy=(idx, total), xytext=(0, 3),
                             textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=8.5)

    axes[1].annotate('Cao điểm bữa tối (17h-21h)\nChiếm 85.1% đơn hoàn tiền', xy=(8, 12), xytext=(3.5, 10.5),
                     arrowprops=dict(facecolor=CORAL, shrink=0.05, width=1.2, headwidth=4),
                     fontweight='bold', fontsize=8.5, bbox=dict(boxstyle='round,pad=0.2', facecolor='yellow', alpha=0.7))

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '27_refund_reason_channel_analysis.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 28: Drink Attachment Rate & Basket Cross-Selling
    # ---------------------------------------------------------
    orders_basket = items_df.groupby(['Date', 'Time']).agg({'Category': list, 'Net Sales': 'sum'}).reset_index()
    orders_basket['Has_Food'] = orders_basket['Category'].apply(lambda cats: any(c in ['Chicken', 'K-Main', 'Burgers', 'K-BBQ'] for c in cats))
    orders_basket['Has_Drink'] = orders_basket['Category'].apply(lambda cats: any(c in ['Soft Drinks', 'Alcohol'] for c in cats))

    food_only = orders_basket[orders_basket['Has_Food']]
    drink_att_pct = food_only['Has_Drink'].mean() * 100
    aov_with_drink = orders_basket[orders_basket['Has_Drink']]['Net Sales'].mean()
    aov_without_drink = orders_basket[~orders_basket['Has_Drink']]['Net Sales'].mean()

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))

    axes[0].pie([drink_att_pct, 100 - drink_att_pct], labels=['Có gọi Đồ uống', 'Không gọi Đồ uống'],
                autopct='%1.1f%%', colors=[GREEN, GRAY_MUTED], startangle=140, explode=(0.06, 0),
                textprops={'fontweight': 'bold', 'fontsize': 9.5})
    axes[0].set_title('Tỷ lệ Kèm Đồ uống trong Đơn Món Ăn (%)', fontweight='bold', fontsize=10, color=NAVY)

    bars_aov = axes[1].bar(['Đơn KHÔNG kèm Đồ uống', 'Đơn CÓ kèm Đồ uống'], [aov_without_drink, aov_with_drink], color=[GRAY_MUTED, GREEN], width=0.4)
    axes[1].set_title('Tác động của Đồ uống lên Giá trị Đơn (AOV - $)', fontweight='bold', fontsize=10, color=NAVY)
    axes[1].set_ylabel('AOV ($/đơn)')
    for bar in bars_aov:
        h = bar.get_height()
        axes[1].annotate(f'${h:.2f}', xy=(bar.get_x() + bar.get_width()/2, h), xytext=(0, 3),
                         textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=9.5)
    axes[1].set_ylim(0, aov_with_drink * 1.2)

    fig.suptitle("Phân tích Cơ hội Bán chéo Đồ uống (Drink Attachment & Cross-Selling)", fontsize=13, fontweight='bold', color=NAVY, y=0.98)
    plt.tight_layout()
    plt.subplots_adjust(top=0.85)
    plt.savefig(os.path.join(OUTPUT_DIR, '28_drink_attachment_cross_selling.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 29: Beverage Sizing Preference
    # ---------------------------------------------------------
    bev_items = items_raw[items_raw['Price Point Name'].isin(['Asahi', 'Cass', 'Peach', 'Grape', '500ml', 'Corona', 'Apple Mango', 'Yogurt'])]
    bev_summary = bev_items.groupby('Price Point Name')['Qty'].sum().sort_values(ascending=False).reset_index()

    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.bar(bev_summary['Price Point Name'], bev_summary['Qty'], color=TEAL, width=0.45)
    set_chart_title(ax, "Sản lượng Tiêu thụ Đồ uống Nhập khẩu và Quy cách Dung tích")
    ax.set_ylabel('Sản lượng (Qty)')

    for bar in bars:
        h = bar.get_height()
        ax.annotate(f'{int(h)}', xy=(bar.get_x() + bar.get_width()/2, h), xytext=(0, 3),
                    textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=9)

    ax.set_ylim(0, max(bev_summary['Qty']) * 1.18)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '29_beverage_variant_size_preference.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 30: Payment Cost & Fee Breakdown
    # ---------------------------------------------------------
    tender_summary = trans_proc.agg({
        'Card': 'sum',
        'Cash': 'sum',
        'Other Tender': 'sum',
        'Fees': lambda x: np.abs(x.sum())
    })

    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    tender_vals = [tender_summary['Card'], tender_summary['Cash'], tender_summary['Fees']]
    tender_labels = ['Thanh toán Thẻ (Card)', 'Tiền mặt (Cash)', 'Tổng Phí POS Khấu trừ (Fees)']
    bars = ax.bar(tender_labels, tender_vals, color=[BLUE, GREEN, CORAL], width=0.4)
    set_chart_title(ax, "Cơ cấu Doanh số theo Phương thức Thanh toán và Phí Xử lý POS")
    ax.set_ylabel('Tổng giá trị ($)')

    for bar in bars:
        h = bar.get_height()
        ax.annotate(f'${h/1000:.1f}K', xy=(bar.get_x() + bar.get_width()/2, h), xytext=(0, 3),
                    textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=9.5)

    ax.set_ylim(0, max(tender_vals) * 1.18)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '30_payment_cost_fee_breakdown.png'), dpi=300)
    plt.close()

    print("Phase 2: Exploratory Charts...")

    # ---------------------------------------------------------
    # Chart 10: Traffic vs Sales Scatter
    # ---------------------------------------------------------
    traffic_sales = daily_overview[daily_overview['Visits'] > 0].copy()

    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.regplot(data=traffic_sales, x='Visits', y='Net Sales', ax=ax,
                scatter_kws={'alpha': 0.6, 'color': BLUE, 's': 32}, line_kws={'color': CORAL, 'linewidth': 1.8})

    corr_val = traffic_sales['Visits'].corr(traffic_sales['Net Sales'])
    ax.text(0.05, 0.88, f'Pearson r = {corr_val:.2f}', transform=ax.transAxes,
            fontsize=10, fontweight='bold', bbox=dict(boxstyle='round,pad=0.4', facecolor='white', edgecolor=BLUE, alpha=0.9))

    set_chart_title(ax, "Tương quan giữa Lượt truy cập (Visits) và Doanh thu Net Sales")
    ax.set_xlabel('Lượt truy cập (Visits)')
    ax.set_ylabel('Doanh thu Net Sales ($)')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '10_traffic_vs_sales_scatter.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 11: Calendar RPV Heatmap
    # ---------------------------------------------------------
    traffic_sales['Day_of_Week'] = pd.Categorical(traffic_sales['Day_of_Week'], categories=dow_order, ordered=True)
    pivot_rpv = traffic_sales.pivot_table(index='Day_of_Week', columns='Month', values='Revenue_per_Visit', aggfunc='mean')

    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    sns.heatmap(pivot_rpv, annot=True, fmt='.2f', cmap='YlGnBu', ax=ax, cbar_kws={'label': 'RPV ($)'}, linewidths=0.5)
    set_chart_title(ax, "Biến động Doanh thu trên mỗi Lượt truy cập (RPV) theo Ngày & Tháng")
    ax.set_xlabel('Tháng')
    ax.set_ylabel('Ngày trong tuần')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '11_rpv_calendar_heatmap.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 12: Pareto 80/20 Dual Axis Chart
    # ---------------------------------------------------------
    items_pareto = items_sales_df[items_sales_df['Category'] != 'Custom Amount'].sort_values('Net Sales', ascending=False).reset_index(drop=True)
    items_pareto['Cumulative_Sales'] = items_pareto['Net Sales'].cumsum()
    total_sales = items_pareto['Net Sales'].sum()
    items_pareto['Cumulative_Pct'] = (items_pareto['Cumulative_Sales'] / total_sales) * 100

    fig, ax1 = plt.subplots(figsize=(10.5, 4.6))
    cutoff_idx = (items_pareto['Cumulative_Pct'] >= 80).idxmax()

    bar_colors = [BLUE if i <= cutoff_idx else '#CBD5E0' for i in range(len(items_pareto))]
    ax1.bar(range(len(items_pareto)), items_pareto['Net Sales'], color=bar_colors, width=0.85, zorder=2)
    ax1.set_ylabel('Doanh thu Net Sales ($)', color=NAVY, fontweight='bold')
    ax1.set_xlabel('Thứ tự Sản phẩm (Xếp theo Doanh thu giảm dần)', color=NAVY, fontweight='bold')
    ax1.set_xlim(-1, len(items_pareto))

    ax2 = ax1.twinx()
    ax2.plot(range(len(items_pareto)), items_pareto['Cumulative_Pct'], color=CORAL, linewidth=2.0, zorder=4)
    ax2.axhline(80, color='#718096', linestyle='--', linewidth=1.2, alpha=0.7, zorder=3)
    ax2.set_ylabel('Tỷ lệ Doanh thu Tích lũy (%)', color=CORAL, fontweight='bold')
    ax2.set_ylim(0, 105)

    ax2.axvline(cutoff_idx, color=AMBER, linestyle=':', linewidth=1.8, zorder=3)
    ax2.text(cutoff_idx + 3, 52, f'Top {cutoff_idx+1} sản phẩm (15.4%)\n→ 80.8% doanh thu',
             fontweight='bold', fontsize=9, color=NAVY,
             bbox=dict(boxstyle='round,pad=0.35', facecolor='white', edgecolor=AMBER, linewidth=1.2))

    set_chart_title(ax1, "Phân tích Quy luật Pareto (80/20) trên Danh mục Thực đơn")
    fig.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '12_pareto_80_20_chart.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 13: Top 10 Revenue Contributing Items
    # ---------------------------------------------------------
    items_sales_clean = items_sales_df[items_sales_df['Category'] != 'Custom Amount'].copy()
    top_items = items_sales_clean.sort_values('Net Sales', ascending=True).tail(10)

    fig, ax = plt.subplots(figsize=(10.5, 5.0))
    bar_colors = [BLUE if cat == 'Chicken' else '#CBD5E0' for cat in top_items['Category']]
    bars = ax.barh(top_items['Item Name'], top_items['Net Sales'], color=bar_colors, height=0.62)

    set_chart_title(ax, "Top 10 Món ăn Đóng góp Doanh thu Lớn nhất Toàn Thực đơn")
    ax.set_xlabel('Doanh thu Net Sales ($)')
    ax.set_xlim(0, max(top_items['Net Sales']) * 1.16)

    for bar in bars:
        w = bar.get_width()
        ax.annotate(f'${w/1000:.1f}K', xy=(w, bar.get_y() + bar.get_height()/2), xytext=(6, 0),
                    textcoords="offset points", ha='left', va='center', fontweight='bold', fontsize=9, color=NAVY)

    legend_elements = [
        Patch(facecolor=BLUE, label='Nhóm Gà rán (Chicken)'),
        Patch(facecolor='#CBD5E0', label='Các nhóm món khác')
    ]
    ax.legend(handles=legend_elements, loc='lower right', frameon=True, fontsize=8.5)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '13_product_contribution_ranking.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 14: Discount Rate vs Volume Scatter Plot
    # ---------------------------------------------------------
    items_sales_clean['Discount_Rate'] = (np.abs(items_sales_clean['Discounts & Comps']) / np.maximum(items_sales_clean['Product Sales'], 1)) * 100

    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    for cat, grp in items_sales_clean.groupby('Category'):
        ax.scatter(grp['Discount_Rate'], grp['Items Sold'], 
                   color=CATEGORY_COLORS.get(cat, '#2B6CB0'), 
                   label=cat, alpha=0.72, s=45, edgecolors='none', zorder=3)

    set_chart_title(ax, "Mối quan hệ giữa Tỷ lệ Chiết khấu (%) và Sản lượng Tiêu thụ")
    ax.set_xlabel('Tỷ lệ Chiết khấu (Discount Rate %)')
    ax.set_ylabel('Sản lượng Bán ra (Items Sold)')

    outlier = items_sales_clean.loc[items_sales_clean['Discount_Rate'].idxmax()]
    ax.annotate(f"{outlier['Item Name']} (K-BBQ)\nDiscount: {outlier['Discount_Rate']:.1f}%, Bán: {int(outlier['Items Sold'])}",
                xy=(outlier['Discount_Rate'], outlier['Items Sold']),
                xytext=(outlier['Discount_Rate'] - 13, outlier['Items Sold'] + 320),
                fontsize=8, fontweight='bold', color='#742A2A',
                arrowprops=dict(arrowstyle='->', color='#742A2A', lw=1.0),
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#FFF5F5', edgecolor='#FEB2B2'))

    ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', frameon=True, fontsize=8.5)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '14_discount_vs_volume_scatter.png'), dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # Chart 15: Weekly Category Demand Heatmap (Mean Qty per Operating Day)
    # ---------------------------------------------------------
    items_clean_dow = items_df[items_df['Category'] != 'Custom Amount'].copy()
    items_clean_dow['Date_dt'] = pd.to_datetime(items_clean_dow['Date'])
    items_clean_dow['Day_of_Week'] = items_clean_dow['Date_dt'].dt.day_name()
    items_clean_dow['Day_of_Week'] = pd.Categorical(items_clean_dow['Day_of_Week'], categories=dow_order, ordered=True)

    daily_cat_dow = items_clean_dow.groupby(['Date', 'Day_of_Week', 'Category'], observed=False)['Qty'].sum().reset_index()
    pivot_cat_dow = daily_cat_dow.groupby(['Category', 'Day_of_Week'], observed=False)['Qty'].mean().unstack(level='Day_of_Week').fillna(0)

    fig, ax = plt.subplots(figsize=(10.0, 5.0))
    sns.heatmap(pivot_cat_dow, annot=True, fmt='.1f', cmap='YlGnBu', ax=ax, cbar_kws={'label': 'Sản lượng trung bình / ngày (Qty)'}, linewidths=0.5)
    set_chart_title(ax, "Mẫu hình Nhu cầu Tiêu thụ Trung bình theo Danh mục & Ngày trong tuần")
    ax.set_xlabel('Ngày trong tuần')
    ax.set_ylabel('Danh mục')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '15_dow_category_heatmap.png'), dpi=300)
    plt.close()

    print("Phase 1 & Phase 2 EDA charts completed successfully!")

if __name__ == '__main__':
    try:
        from pipeline.preprocessing import load_and_prepare_views
    except (ImportError, ModuleNotFoundError):
        from preprocessing import load_and_prepare_views
    views = load_and_prepare_views()
    run_eda_phase(views)
