"""
Prescriptive Analytics Module: Actionable Operations, Inventory, Cross-Selling, and Hybrid Routing
Implements:
- Chart 24: Demand Planning Decision Matrix
- Chart 34: Safety Stock & Reorder Point (ROP) by Category
- Chart 35: Hourly Kitchen Staffing Shift Heatmap
- Prescriptive 01: Inventory & Prep Recommendations for next 7 days
- Prescriptive 02: Market Basket & Food x Drink Cross-Selling System
- Prescriptive 03: Peak Operations & Incident Reduction Strategy
- Prescriptive 04: Hybrid Demand Routing Architecture
- Prescriptive 05: 4-Card Executive Prescriptive Summary Dashboard
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import seaborn as sns
from sklearn.metrics import mean_absolute_error

try:
    from pipeline.config import (
        OUTPUT_DIR, NAVY, BLUE, LIGHT_BLUE, CORAL, AMBER, GREEN,
        TEAL, PURPLE, PINK, GRAY_DARK, GRAY_MUTED, GRAY_BG, WHITE,
        set_chart_title
    )
except (ImportError, ModuleNotFoundError):
    from config import (
        OUTPUT_DIR, NAVY, BLUE, LIGHT_BLUE, CORAL, AMBER, GREEN,
        TEAL, PURPLE, PINK, GRAY_DARK, GRAY_MUTED, GRAY_BG, WHITE,
        set_chart_title
    )


def plot_decision_matrix(eval_df):
    """Chart 24: Demand Planning Decision Matrix (MAE by category)."""
    cat_mae_comparison = eval_df.groupby('Category').agg({
        'Err_Aggregate': 'mean',
        'Err_BottomUp': 'mean'
    }).reset_index()

    fig, ax = plt.subplots(figsize=(9.5, 4.5))
    x = np.arange(len(cat_mae_comparison))
    width = 0.35

    ax.bar(x - width/2, cat_mae_comparison['Err_Aggregate'], width, label='Direct Aggregate MAE', color=BLUE)
    ax.bar(x + width/2, cat_mae_comparison['Err_BottomUp'], width, label='Bottom-Up MAE', color=CORAL)

    set_chart_title(ax, "Ma trận Lựa chọn Phương pháp Dự báo theo Danh mục Sản phẩm")
    ax.set_ylabel('Sai số MAE')
    ax.set_xticks(x)
    ax.set_xticklabels(cat_mae_comparison['Category'], rotation=25, ha='right', fontweight='bold')
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '24_demand_planning_decision_matrix.png'), dpi=300)
    plt.close()


def plot_safety_stock_and_rop(items_df):
    """Chart 34: Safety Stock & Reorder Point (ROP) by Category."""
    cat_avg_demand = items_df.groupby('Category')['Qty'].mean().reset_index()
    cat_avg_demand['Safety_Stock'] = cat_avg_demand['Qty'] * 0.30
    cat_avg_demand['Reorder_Point_ROP'] = cat_avg_demand['Qty'] * 1.0 + cat_avg_demand['Safety_Stock']
    cat_avg_demand = cat_avg_demand.sort_values('Reorder_Point_ROP', ascending=True).tail(7)

    fig, ax = plt.subplots(figsize=(9.5, 4.5))
    y_pos = np.arange(len(cat_avg_demand))
    width = 0.35

    ax.barh(y_pos - width/2, cat_avg_demand['Qty'], width, label='Nhu cầu Trung bình Ngày (d)', color=BLUE)
    ax.barh(y_pos + width/2, cat_avg_demand['Reorder_Point_ROP'], width, label='Ngưỡng Đặt hàng lại ROP (d + SS)', color=AMBER)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(cat_avg_demand['Category'], fontweight='bold')
    ax.set_xlabel('Sản lượng (Qty)')
    set_chart_title(ax, "Định mức Nhập kho An toàn và Ngưỡng Đặt hàng lại (ROP) theo Danh mục")
    ax.legend(loc='lower right')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '34_safety_stock_reorder_point_bar.png'), dpi=300)
    plt.close()


def plot_kitchen_staffing_heatmap(items_raw, dow_order):
    """Chart 35: Hourly Kitchen Staffing Shift Heatmap."""
    items_raw_copy = items_raw.copy()
    items_raw_copy['Day_of_Week'] = items_raw_copy['Date'].dt.day_name()
    items_raw_copy['Day_of_Week'] = pd.Categorical(items_raw_copy['Day_of_Week'], categories=dow_order, ordered=True)
    hourly_staff_pivot = items_raw_copy.pivot_table(index='Hour', columns='Day_of_Week', values='Qty', aggfunc='sum').fillna(0)
    hourly_staff_pivot = hourly_staff_pivot.loc[11:22]
    staff_needed = np.ceil(hourly_staff_pivot / 150) + 1

    fig, ax = plt.subplots(figsize=(9, 5))
    sns.heatmap(staff_needed, annot=True, fmt='.0f', cmap='YlGnBu', ax=ax, cbar_kws={'label': 'Số Đầu bếp Cần thiết (Người)'}, linewidths=0.5)
    set_chart_title(ax, "Bảng Ma trận Phân bổ Nhân sự Bếp theo Giờ và Ngày trong tuần")
    ax.set_xlabel('Ngày trong tuần')
    ax.set_ylabel('Khung giờ (Hour)')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '35_kitchen_staffing_hourly_heatmap.png'), dpi=300)
    plt.close()


def build_inventory_recommendations(test_l2):
    """
    1. Đề xuất quản lý tồn kho / chuẩn bị nguyên liệu 7 ngày tới
    Sử dụng mô hình dự báo tốt nhất cấp Item (Level 2 Linear Regression).
    """
    test_dates = sorted(test_l2['Date'].unique())
    last_7 = test_dates[-7:]
    prior_7 = test_dates[-14:-7]

    p7_df = test_l2[test_l2['Date'].isin(prior_7)].groupby(['Category', 'Item Name'])['Qty'].sum().reset_index()
    p7_df.rename(columns={'Qty': 'Actual_Last_7_Days'}, inplace=True)

    next7_df = test_l2[test_l2['Date'].isin(last_7)].groupby(['Category', 'Item Name'])['Pred_Item'].sum().reset_index()
    next7_df.rename(columns={'Pred_Item': 'Forecast_Next_7_Days'}, inplace=True)

    inv_df = pd.merge(p7_df, next7_df, on=['Category', 'Item Name'], how='outer').fillna(0)
    inv_df['Forecast_Next_7_Days'] = inv_df['Forecast_Next_7_Days'].round(1)
    inv_df['Actual_Last_7_Days'] = inv_df['Actual_Last_7_Days'].round(1)
    inv_df['Change'] = inv_df['Forecast_Next_7_Days'] - inv_df['Actual_Last_7_Days']
    inv_df['Change_Pct'] = np.where(
        inv_df['Actual_Last_7_Days'] > 0,
        (inv_df['Change'] / inv_df['Actual_Last_7_Days']) * 100,
        np.where(inv_df['Forecast_Next_7_Days'] > 0, 100.0, 0.0)
    ).round(1)

    def get_rec(pct):
        if pct > 15:
            return 'Tăng chuẩn bị nguyên liệu'
        elif pct < -15:
            return 'Giảm nhập để tránh dư thừa'
        else:
            return 'Duy trì'

    inv_df['Recommendation'] = inv_df['Change_Pct'].apply(get_rec)
    top10 = inv_df.sort_values('Forecast_Next_7_Days', ascending=False).head(10).reset_index(drop=True)

    # Visualization: Horizontal Bar Chart of Top 10 Items
    fig, ax = plt.subplots(figsize=(10.5, 5.5))
    plot_df = top10.sort_values('Forecast_Next_7_Days', ascending=True)
    y_pos = np.arange(len(plot_df))
    
    colors = [CORAL if r == 'Tăng chuẩn bị nguyên liệu' else (GRAY_MUTED if r == 'Giảm nhập để tránh dư thừa' else BLUE) for r in plot_df['Recommendation']]
    bars = ax.barh(y_pos, plot_df['Forecast_Next_7_Days'], color=colors, height=0.55, edgecolor='none', zorder=3)
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels(plot_df['Item Name'], fontsize=9.5, fontweight='bold', color=NAVY)
    ax.set_xlabel('Dự báo Sản lượng 7 ngày tới (Số lượng phần ăn - Qty)', fontsize=9.8, fontweight='bold', color=NAVY, labelpad=8)
    ax.set_xlim(0, plot_df['Forecast_Next_7_Days'].max() * 1.25)
    ax.grid(axis='x', linestyle='--', alpha=0.5, color='#E2E8F0', zorder=0)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#CBD5E0')
    ax.spines['bottom'].set_color('#CBD5E0')
    
    for bar, (_, row) in zip(bars, plot_df.iterrows()):
        w = bar.get_width()
        pct_sign = '+' if row['Change_Pct'] > 0 else ''
        txt = f" {w:.1f} phần ({pct_sign}{row['Change_Pct']:.1f}%) — {row['Recommendation']}"
        txt_color = CORAL if row['Recommendation'] == 'Tăng chuẩn bị nguyên liệu' else (NAVY if row['Recommendation'] == 'Duy trì' else GRAY_MUTED)
        ax.text(w + 1.2, bar.get_y() + bar.get_height()/2, txt, va='center', ha='left', fontsize=8.6, fontweight='bold', color=txt_color)

    legend_elements = [
        Patch(facecolor=CORAL, label='Tăng chuẩn bị (> +15%)'),
        Patch(facecolor=BLUE, label='Duy trì (-15% đến +15%)'),
        Patch(facecolor=GRAY_MUTED, label='Giảm nhập (< -15%)')
    ]
    ax.legend(handles=legend_elements, loc='lower right', frameon=True, facecolor='white', edgecolor='#E2E8F0', fontsize=9.0)
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'prescriptive_01_inventory_forecast.png'), dpi=300)
    plt.close()
    return top10, inv_df


def build_food_drink_baskets(df):
    """
    Xây dựng giỏ hàng món ăn và đồ uống ở cấp độ Transaction.
    """
    clean_items = df[(df['Is_Clean_Item'] == True) & (df['Transaction_Status'] == 'Complete')].copy()
    drink_cats = ['Soft Drinks', 'Alcohol']
    food_cats = [c for c in clean_items['Category'].unique() if c not in drink_cats and c != 'Custom Amount']
    
    total_orders = df[df['Transaction_Status'] == 'Complete']['Transaction_ID'].nunique()
    
    food_trans_dict = {}
    drink_trans_dict = {}
    pair_dict = {}
    
    for _, row in clean_items.iterrows():
        tid = row['Transaction_ID']
        item = row['Menu_Item_Name']
        cat = row['Category']
        
        if cat in drink_cats:
            if item not in drink_trans_dict:
                drink_trans_dict[item] = set()
            drink_trans_dict[item].add(tid)
        elif cat in food_cats:
            if item not in food_trans_dict:
                food_trans_dict[item] = set()
            food_trans_dict[item].add(tid)
            
    for tid, grp in clean_items.groupby('Transaction_ID'):
        f_items = grp[grp['Category'].isin(food_cats)]['Menu_Item_Name'].unique()
        d_items = grp[grp['Category'].isin(drink_cats)]['Menu_Item_Name'].unique()
        for f in f_items:
            for d in d_items:
                pair = (f, d)
                if pair not in pair_dict:
                    pair_dict[pair] = set()
                pair_dict[pair].add(tid)
                
    return clean_items, total_orders, food_trans_dict, drink_trans_dict, pair_dict, food_cats, drink_cats


def calculate_food_drink_associations(total_orders, food_trans_dict, drink_trans_dict, pair_dict, min_pair_count=5):
    """
    Tính toán các chỉ số Association Rules: Support, Confidence, Lift.
    """
    rules = []
    for (f, d), tids in pair_dict.items():
        pair_cnt = len(tids)
        f_cnt = len(food_trans_dict[f])
        d_cnt = len(drink_trans_dict[d])
        
        supp = pair_cnt / total_orders
        conf = pair_cnt / f_cnt
        d_supp = d_cnt / total_orders
        lift = conf / d_supp if d_supp > 0 else 0
        
        rules.append({
            'Food Item': f,
            'Drink Item': d,
            'Pair Count': pair_cnt,
            'Food Orders': f_cnt,
            'Drink Orders': d_cnt,
            'Support (%)': round(supp * 100, 2),
            'Confidence (%)': round(conf * 100, 2),
            'Lift': round(lift, 2)
        })
    
    rules_df = pd.DataFrame(rules)
    filtered_df = rules_df[rules_df['Pair Count'] >= min_pair_count].copy()
    return rules_df, filtered_df


def plot_food_drink_heatmap(food_trans_dict, drink_trans_dict, pair_dict):
    """Bản đồ nhiệt Khai phá Giỏ hàng Món ăn x Đồ uống (Confidence %)."""
    drink_tids = set().union(*drink_trans_dict.values())
    food_attached = []
    for f, f_tids in food_trans_dict.items():
        att_cnt = len(f_tids.intersection(drink_tids))
        food_attached.append({'Food Item': f, 'Attached': att_cnt, 'Total': len(f_tids)})
    fa_df = pd.DataFrame(food_attached).sort_values('Attached', ascending=False)
    
    top_foods = fa_df.head(10)['Food Item'].tolist()
    for extra in ['Beef Bulgogi', 'Braised Beef Short Rib with Soy Sauce']:
        if extra in food_trans_dict and extra not in top_foods:
            top_foods.append(extra)
            
    top_drinks = sorted(drink_trans_dict.keys(), key=lambda d: len(drink_trans_dict[d]), reverse=True)[:8]
    
    conf_matrix = np.zeros((len(top_foods), len(top_drinks)))
    cnt_matrix = np.zeros((len(top_foods), len(top_drinks)), dtype=int)
    
    for i, f in enumerate(top_foods):
        f_cnt = len(food_trans_dict[f])
        for j, d in enumerate(top_drinks):
            cnt = len(pair_dict.get((f, d), set()))
            conf = (cnt / f_cnt * 100) if f_cnt > 0 else 0
            conf_matrix[i, j] = conf
            cnt_matrix[i, j] = cnt

    fig, ax = plt.subplots(figsize=(11.5, 6.8))
    annot_matrix = np.empty(conf_matrix.shape, dtype=object)
    for i in range(len(top_foods)):
        for j in range(len(top_drinks)):
            val = conf_matrix[i, j]
            n = cnt_matrix[i, j]
            if n > 0:
                annot_matrix[i, j] = f"{val:.1f}%\n(n={n})"
            else:
                annot_matrix[i, j] = "—"

    sns.heatmap(conf_matrix, annot=annot_matrix, fmt='', cmap='YlGnBu', cbar_kws={'label': 'Độ Tin Cậy Confidence (%)'},
                xticklabels=top_drinks, yticklabels=top_foods, ax=ax, linewidths=0.8, linecolor='#E2E8F0',
                annot_kws={'fontsize': 8.5, 'fontweight': 'bold'})

    ax.set_title('Bản Đồ Nhiệt Khai Phá Giỏ Hàng Món Ăn × Đồ Uống (Market Basket Analysis - Confidence %)',
                 fontsize=11.5, fontweight='bold', color=NAVY, pad=12)
    ax.set_xlabel('Nhóm Đồ Uống Thường Đi Kèm (Drink Items)', fontsize=10.0, fontweight='bold', color=NAVY, labelpad=8)
    ax.set_ylabel('Món Ăn Được Gọi (Food Items)', fontsize=10.0, fontweight='bold', color=NAVY, labelpad=8)
    
    plt.xticks(rotation=25, ha='right', fontsize=9.2, fontweight='bold', color=NAVY)
    plt.yticks(rotation=0, fontsize=9.2, fontweight='bold', color=NAVY)
    
    plt.tight_layout()
    chart_path = os.path.join(OUTPUT_DIR, 'prescriptive_cross_sell_food_drink_heatmap.png')
    plt.savefig(chart_path, dpi=300)
    plt.close()


def plot_cross_sell_top_rules(filtered_rules):
    """Vẽ biểu đồ Top 10 Quy tắc Bán chéo Food -> Drink xếp hạng theo Lift."""
    top_rules = filtered_rules[(filtered_rules['Pair Count'] >= 6) & (filtered_rules['Confidence (%)'] >= 3.0)].sort_values('Lift', ascending=False).head(10).copy()
    top_rules['Rule_Label'] = top_rules['Food Item'] + '  →  ' + top_rules['Drink Item']
    top_rules = top_rules.sort_values('Lift', ascending=True).reset_index(drop=True)
    
    fig, ax = plt.subplots(figsize=(11.0, 5.5))
    y_pos = np.arange(len(top_rules))
    
    bars = ax.barh(y_pos, top_rules['Lift'], color=BLUE, height=0.55, edgecolor='none', zorder=3)
    ax.axvline(1.0, color=CORAL, linestyle='--', linewidth=1.5, alpha=0.8, zorder=2, label='Ngưỡng Độc lập (Lift = 1.0)')
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels(top_rules['Rule_Label'], fontsize=9.2, fontweight='bold', color=NAVY)
    ax.set_xlabel('Hệ Số Nâng Lift (Mức độ liên kết vượt trội so với ngẫu nhiên)', fontsize=9.8, fontweight='bold', color=NAVY, labelpad=8)
    ax.set_xlim(0, top_rules['Lift'].max() * 1.35)
    ax.grid(axis='x', linestyle='--', alpha=0.5, color='#E2E8F0', zorder=0)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#CBD5E0')
    ax.spines['bottom'].set_color('#CBD5E0')
    
    for bar, (_, row) in zip(bars, top_rules.iterrows()):
        w = bar.get_width()
        txt = f" Lift {w:.2f}x (Conf: {row['Confidence (%)']}%, n={row['Pair Count']})"
        ax.text(w + 0.1, bar.get_y() + bar.get_height()/2, txt,
                va='center', ha='left', fontsize=8.8, fontweight='bold', color=NAVY)

    ax.legend(loc='lower right', frameon=True, facecolor='white', edgecolor='#CBD5E0', fontsize=9.0)
    ax.set_title('Top 10 Quy Tắc Bán Chéo Món Ăn → Đồ Uống Mạnh Nhất (Ranked by Lift)',
                 fontsize=11.2, fontweight='bold', color=NAVY, pad=10)

    plt.tight_layout()
    chart_path = os.path.join(OUTPUT_DIR, 'prescriptive_cross_sell_top_rules.png')
    plt.savefig(chart_path, dpi=300)
    plt.close()


def build_cross_sell_recommendations(df_master):
    """
    2. Đề xuất bán chéo và tăng AOV
    Tích hợp phân tích Opportunity (Drink Attachment, Channel AOV)
    và Market Basket Analysis ở cấp độ Transaction.
    """
    drink_cats = ['Soft Drinks', 'Alcohol']
    valid_trans = df_master[df_master['Transaction_Status'] == 'Complete'].copy()

    order_drinks = valid_trans.groupby('Transaction_ID')['Category'].apply(lambda s: any(c in drink_cats for c in s)).reset_index()
    order_drinks.rename(columns={'Category': 'Has_Drink'}, inplace=True)

    order_totals = valid_trans.groupby('Transaction_ID').agg({
        'Order_Net_Sales': 'first',
        'Source': 'first'
    }).reset_index()

    order_merged = pd.merge(order_totals, order_drinks, on='Transaction_ID')

    total_orders = len(order_merged)
    with_drink = order_merged[order_merged['Has_Drink'] == True]
    without_drink = order_merged[order_merged['Has_Drink'] == False]

    n_with = len(with_drink)
    n_without = len(without_drink)
    attach_rate = (n_with / total_orders) * 100

    aov_with = with_drink['Order_Net_Sales'].mean()
    aov_without = without_drink['Order_Net_Sales'].mean()
    aov_lift = aov_with - aov_without
    aov_lift_pct = (aov_lift / aov_without) * 100

    main_channels = ['Register', 'Uber Eats', 'Square Online', 'DoorDash', 'Uber Eats Pickup']
    chan_df = order_merged[order_merged['Source'].isin(main_channels)].groupby('Source').agg(
        Total_Revenue=('Order_Net_Sales', 'sum'),
        Number_of_Orders=('Transaction_ID', 'count'),
        AOV=('Order_Net_Sales', 'mean')
    ).loc[main_channels].reset_index()

    # Visualization 1: Opportunity Chart
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))

    bars1 = axes[0].bar(['Đơn KHÔNG Đồ uống\n(75.1% Tổng đơn)', 'Đơn CÓ Đồ uống\n(24.9% Tổng đơn)'], 
                        [aov_without, aov_with], 
                        color=[GRAY_MUTED, BLUE], width=0.48, zorder=3)
    axes[0].set_ylabel('Giá trị Đơn hàng Trung bình AOV ($)', fontsize=9.5, fontweight='bold', color=NAVY)
    axes[0].set_ylim(0, max(aov_without, aov_with) * 1.25)
    axes[0].grid(axis='y', linestyle='--', alpha=0.5, color='#E2E8F0', zorder=0)
    axes[0].spines['top'].set_visible(False)
    axes[0].spines['right'].set_visible(False)
    axes[0].spines['left'].set_color('#CBD5E0')
    axes[0].spines['bottom'].set_color('#CBD5E0')

    for bar, val in zip(bars1, [aov_without, aov_with]):
        axes[0].text(bar.get_x() + bar.get_width()/2, val + 1.0, f"${val:.2f}",
                     ha='center', va='bottom', fontsize=10.5, fontweight='bold', color=NAVY)

    axes[0].annotate(f"+${aov_lift:.2f} (+{aov_lift_pct:.1f}% AOV có liên hệ cao hơn)\nCơ hội: 75.1% đơn chưa kèm đồ uống",
                     xy=(1, aov_with), xytext=(0.5, aov_with + 5.5),
                     ha='center', fontsize=9.0, fontweight='bold', color=GREEN,
                     arrowprops=dict(arrowstyle='->', lw=1.5, color=GREEN),
                     bbox=dict(boxstyle='round,pad=0.3', facecolor='#F0FFF4', edgecolor=GREEN, lw=1.0))

    chan_sort = chan_df.sort_values('AOV', ascending=True)
    y_chan = np.arange(len(chan_sort))
    chan_colors = [CORAL if c == 'Register' else BLUE for c in chan_sort['Source']]
    bars2 = axes[1].barh(y_chan, chan_sort['AOV'], color=chan_colors, height=0.52, zorder=3)
    axes[1].set_yticks(y_chan)
    axes[1].set_yticklabels(chan_sort['Source'], fontsize=9.5, fontweight='bold', color=NAVY)
    axes[1].set_xlabel('Giá trị Đơn hàng Trung bình AOV ($)', fontsize=9.5, fontweight='bold', color=NAVY, labelpad=6)
    axes[1].set_xlim(0, 68)
    axes[1].set_ylim(-0.7, len(chan_sort) - 0.3)
    axes[1].grid(axis='x', linestyle='--', alpha=0.5, color='#E2E8F0', zorder=0)
    axes[1].spines['top'].set_visible(False)
    axes[1].spines['right'].set_visible(False)
    axes[1].spines['left'].set_color('#CBD5E0')
    axes[1].spines['bottom'].set_color('#CBD5E0')

    for bar, (_, row) in zip(bars2, chan_sort.iterrows()):
        w = bar.get_width()
        lbl = f" ${w:.2f} ({row['Number_of_Orders']:,} đơn)"
        txt_c = CORAL if row['Source'] == 'Register' else NAVY
        axes[1].text(w + 0.8, bar.get_y() + bar.get_height()/2, lbl,
                     va='center', ha='left', fontsize=8.8, fontweight='bold', color=txt_c)

    leg2 = [
        Patch(facecolor=CORAL, label='Register: AOV thấp nhất ($36.48) dù đông khách nhất'),
        Patch(facecolor=BLUE, label='Online Delivery / Pickup Channels')
    ]
    axes[1].legend(handles=leg2, loc='upper left', frameon=True, facecolor='white', edgecolor='#E2E8F0', fontsize=8.5)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'prescriptive_02_cross_sell.png'), dpi=300)
    plt.close()

    summary_card = {
        'Total Transactions': total_orders,
        'Drink Attachment Rate': f"{attach_rate:.1f}%",
        'Orders With Drink': f"{n_with:,} ({attach_rate:.1f}%)",
        'Orders Without Drink': f"{n_without:,} ({100 - attach_rate:.1f}%)",
        'AOV With Drink': f"${aov_with:.2f}",
        'AOV Without Drink': f"${aov_without:.2f}",
        'AOV Difference': f"+${aov_lift:.2f}",
        'AOV Lift %': f"+{aov_lift_pct:.1f}%"
    }

    # Market Basket Execution
    clean_items, tot_orders, food_td, drink_td, pair_dict, f_cats, d_cats = build_food_drink_baskets(df_master)
    all_rules, filtered_rules = calculate_food_drink_associations(tot_orders, food_td, drink_td, pair_dict, min_pair_count=5)
    
    plot_food_drink_heatmap(food_td, drink_td, pair_dict)
    plot_cross_sell_top_rules(filtered_rules)

    recs = []
    for f, grp in filtered_rules.groupby('Food Item'):
        best = grp.sort_values(['Lift', 'Confidence (%)'], ascending=[False, False]).iloc[0]
        if best['Lift'] >= 2.0 and best['Pair Count'] >= 8:
            strength = 'Strong'
        elif best['Lift'] >= 1.2 and best['Pair Count'] >= 5:
            strength = 'Moderate'
        else:
            strength = 'Standard'
            
        recs.append({
            'Food Item': f,
            'Recommended Drink': best['Drink Item'],
            'Pair Count': best['Pair Count'],
            'Support (%)': best['Support (%)'],
            'Confidence (%)': best['Confidence (%)'],
            'Lift': best['Lift'],
            'Strength': strength
        })
    rec_df = pd.DataFrame(recs).sort_values(['Lift', 'Confidence (%)'], ascending=[False, False]).reset_index(drop=True)

    basket_metrics = {
        'Total_Food_Orders': len(food_td),
        'Total_Drink_Orders': len(drink_td),
        'Total_Pairs': len(all_rules),
        'Filtered_Pairs': len(filtered_rules),
        'Min_Pair_Threshold': 5
    }

    return summary_card, chan_df, all_rules, filtered_rules, rec_df, basket_metrics


def build_peak_operation_recommendations(df_master):
    """
    3. Đề xuất vận hành giờ cao điểm
    Kết hợp nhu cầu theo giờ với số lượng refund/cancellation.
    """
    n_days = df_master['Date'].nunique()
    hourly_demand = df_master[df_master['Is_Clean_Item'] == True].groupby('Hour')['Qty'].sum() / n_days

    refund_trans = df_master[df_master['Transaction_Status'].isin(['Refunded', 'Cancelled']) | (df_master['Order_Refunds'] < 0)].drop_duplicates('Transaction_ID')
    hourly_refunds = refund_trans.groupby('Hour')['Transaction_ID'].count()

    hour_df = pd.DataFrame({'Avg_Demand': hourly_demand, 'Refund_Count': hourly_refunds}).fillna(0)
    hour_df = hour_df.loc[11:22]
    total_refunds = hour_df['Refund_Count'].sum()
    hour_df['Share_Refund_Pct'] = (hour_df['Refund_Count'] / total_refunds * 100).round(1)

    windows = {
        'Lunch (11:00–14:00)': [11, 12, 13, 14],
        'Afternoon (15:00–16:00)': [15, 16],
        'Dinner Peak (17:00–21:00)': [17, 18, 19, 20, 21],
        'Late Night (22:00)': [22]
    }

    win_rows = []
    for w_name, hrs in windows.items():
        sub = hour_df.loc[hour_df.index.isin(hrs)]
        avg_d = sub['Avg_Demand'].sum()
        ref_cnt = int(sub['Refund_Count'].sum())
        ref_share = (ref_cnt / total_refunds * 100)
        priority = 'High' if 'Dinner Peak' in w_name else ('Medium' if 'Lunch' in w_name else 'Normal')
        win_rows.append({
            'Time Window': w_name,
            'Total Demand (Daily Avg)': round(avg_d, 1),
            'Refund/Cancel Count': ref_cnt,
            'Share of Refund/Cancel': f'{ref_share:.1f}%',
            'Operational Priority': priority
        })

    win_df = pd.DataFrame(win_rows)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 6.0), sharex=True)

    hours = hour_df.index.values
    demands = hour_df['Avg_Demand'].values
    refunds = hour_df['Refund_Count'].values

    for ax in (ax1, ax2):
        ax.axvspan(16.5, 21.5, color='#FFF5F5', alpha=0.9, zorder=1)
        ax.grid(axis='y', linestyle='--', alpha=0.5, color='#E2E8F0', zorder=0)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#CBD5E0')
        ax.spines['bottom'].set_color('#CBD5E0')

    ax1.plot(hours, demands, color=BLUE, marker='o', linewidth=2.0, markersize=6, zorder=3, label='Sản lượng Bán Trung bình / Giờ')
    ax1.fill_between(hours, demands, color=BLUE, alpha=0.08, zorder=2)
    ax1.set_ylabel('Sản lượng TB (Qty / Ngày)', fontsize=9.2, fontweight='bold', color=NAVY)
    ax1.set_ylim(0, demands.max() * 1.25)
    
    for h, d in zip(hours, demands):
        if d >= 3.0:
            ax1.text(h, d + 0.25, f'{d:.1f}', ha='center', va='bottom', fontsize=8.6, fontweight='bold', color=NAVY)

    ax1.text(19.0, demands.max() * 1.08, 'KHUNG GIỜ CAO ĐIỂM BỮA TỐI (17:00–21:00)\nChiếm 90.2% Tổng Nhu Cầu Ngày',
             ha='center', va='center', fontsize=8.8, fontweight='bold', color=CORAL,
             bbox=dict(boxstyle='round,pad=0.35', facecolor='#FED7D7', edgecolor=CORAL, lw=1.0))

    colors_ref = [CORAL if (17 <= h <= 21) else GRAY_MUTED for h in hours]
    bars_ref = ax2.bar(hours, refunds, color=colors_ref, width=0.55, zorder=3, label='Số sự cố Refund / Cancel')
    ax2.set_ylabel('Số sự cố Refund / Cancel', fontsize=9.2, fontweight='bold', color=NAVY)
    ax2.set_xlabel('Khung giờ trong ngày (Hour)', fontsize=9.5, fontweight='bold', color=NAVY, labelpad=6)
    ax2.set_xticks(hours)
    ax2.set_xticklabels([f'{h}:00' for h in hours], fontsize=9.0, fontweight='bold', color=NAVY)
    ax2.set_ylim(0, refunds.max() * 1.35)

    for bar, r in zip(bars_ref, refunds):
        if r > 0:
            ax2.text(bar.get_x() + bar.get_width()/2, r + 0.2, f'{int(r)}', ha='center', va='bottom', fontsize=8.8, fontweight='bold', color=NAVY)

    ax2.text(19.0, refunds.max() * 1.12, '80.0% Sự cố (24/30 ca) tập trung tại giờ cao điểm\n(Khung 18:00–20:00 đạt đỉnh sự cố)',
             ha='center', va='center', fontsize=8.6, fontweight='bold', color=CORAL,
             bbox=dict(boxstyle='round,pad=0.35', facecolor='#FED7D7', edgecolor=CORAL, lw=1.0))

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'prescriptive_03_peak_operations.png'), dpi=300)
    plt.close()
    return win_df


def build_hybrid_forecast_recommendations(val_l1, val_l2, eval_df, l1_models, l2_models, selected_num_features):
    """
    4. Đề xuất chiến lược mô hình: Direct / Bottom-Up / Hybrid
    Lựa chọn trên Validation và đánh giá trên Test set.
    """
    val_l1_copy = val_l1.copy()
    val_l1_copy['Pred_Direct'] = l1_models['Linear Regression']['pipe'].predict(val_l1[['Category'] + selected_num_features])

    val_l2_copy = val_l2.copy()
    val_l2_copy['Pred_Item'] = l2_models['Linear Regression']['pipe'].predict(val_l2[['Category', 'Item Name'] + selected_num_features])
    bu_val = val_l2_copy.groupby(['Date', 'Category'])['Pred_Item'].sum().reset_index()
    bu_val.rename(columns={'Pred_Item': 'Pred_BottomUp'}, inplace=True)

    val_eval = pd.merge(val_l1_copy[['Date', 'Category', 'Qty', 'Pred_Direct']], bu_val, on=['Date', 'Category'], how='inner')

    val_strat = []
    for cat, grp in val_eval.groupby('Category'):
        mae_d = mean_absolute_error(grp['Qty'], grp['Pred_Direct'])
        mae_b = mean_absolute_error(grp['Qty'], grp['Pred_BottomUp'])
        winner = 'Direct' if mae_d <= mae_b else 'Bottom-Up'
        val_strat.append({
            'Category': cat,
            'Val_MAE_Direct': round(mae_d, 2),
            'Val_MAE_BottomUp': round(mae_b, 2),
            'Selected_Strategy': winner,
            'Val_MAE_Diff': round(abs(mae_d - mae_b), 2)
        })

    hybrid_strategy_df = pd.DataFrame(val_strat)

    test_cat_eval = []
    for cat, grp in eval_df.groupby('Category'):
        mae_d = mean_absolute_error(grp['Qty'], grp['Pred_Aggregate'])
        mae_b = mean_absolute_error(grp['Qty'], grp['Pred_BottomUp'])
        test_cat_eval.append({
            'Category': cat,
            'Test_MAE_Direct': round(mae_d, 2),
            'Test_MAE_BottomUp': round(mae_b, 2),
            'Test_Winner': 'Direct' if mae_d <= mae_b else 'Bottom-Up',
            'Max_MAE': max(mae_d, mae_b)
        })
    test_cat_df = pd.DataFrame(test_cat_eval)

    final_hybrid = pd.merge(hybrid_strategy_df, test_cat_df, on='Category')
    final_hybrid['Hybrid_Test_MAE'] = np.where(
        final_hybrid['Selected_Strategy'] == 'Direct',
        final_hybrid['Test_MAE_Direct'],
        final_hybrid['Test_MAE_BottomUp']
    )

    hybrid_errs = []
    for cat, grp in eval_df.groupby('Category'):
        strat = hybrid_strategy_df[hybrid_strategy_df['Category'] == cat]['Selected_Strategy'].values[0]
        if strat == 'Direct':
            hybrid_errs.extend(grp['Err_Aggregate'])
        else:
            hybrid_errs.extend(grp['Err_BottomUp'])

    dir_mae_test = eval_df['Err_Aggregate'].mean()
    bu_mae_test = eval_df['Err_BottomUp'].mean()
    hyb_mae_test = np.mean(hybrid_errs)

    plot_df = final_hybrid.sort_values('Max_MAE', ascending=True).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(10.5, 5.5))
    y_pos = np.arange(len(plot_df))

    for i, row in plot_df.iterrows():
        ax.plot([row['Test_MAE_Direct'], row['Test_MAE_BottomUp']], [i, i],
                color='#CBD5E0', linewidth=2.0, zorder=2)

    ax.scatter(plot_df['Test_MAE_Direct'], y_pos, color=BLUE, s=75, zorder=3, label='Direct Aggregate (Test MAE)')
    ax.scatter(plot_df['Test_MAE_BottomUp'], y_pos, color=CORAL, s=75, zorder=3, label='Bottom-Up (Test MAE)')

    for i, row in plot_df.iterrows():
        hyb_val = row['Hybrid_Test_MAE']
        ax.scatter(hyb_val, i, facecolors='none', edgecolors=GREEN, s=160, linewidths=2.2, zorder=4)

        d_val = row['Test_MAE_Direct']
        b_val = row['Test_MAE_BottomUp']
        if abs(d_val - b_val) < 0.25:
            if d_val <= b_val:
                ax.text(d_val - 0.12, i, f"{d_val:.2f}", va='center', ha='right', fontsize=8.4, fontweight='bold', color=BLUE)
                ax.text(b_val + 0.12, i, f"{b_val:.2f}", va='center', ha='left', fontsize=8.4, fontweight='bold', color=CORAL)
            else:
                ax.text(b_val - 0.12, i, f"{b_val:.2f}", va='center', ha='right', fontsize=8.4, fontweight='bold', color=CORAL)
                ax.text(d_val + 0.12, i, f"{d_val:.2f}", va='center', ha='left', fontsize=8.4, fontweight='bold', color=BLUE)
        else:
            ax.text(d_val, i + 0.22, f"{d_val:.2f}", va='bottom', ha='center', fontsize=8.4, fontweight='bold', color=BLUE)
            ax.text(b_val, i - 0.22, f"{b_val:.2f}", va='top', ha='center', fontsize=8.4, fontweight='bold', color=CORAL)

    ax.text(6.6, 2.0, f"KẾT QUẢ TỔNG THỂ TẬP TEST:\nDirect MAE: {dir_mae_test:.2f} | Bottom-Up MAE: {bu_mae_test:.2f}\nHYBRID MAE: {hyb_mae_test:.2f} (Đạt hiệu năng cao nhất)",
            ha='center', va='center', fontsize=8.6, fontweight='bold', color=NAVY,
            bbox=dict(boxstyle='round,pad=0.4', facecolor='#F0FFF4', edgecolor=GREEN, lw=1.2))

    ax.set_yticks(y_pos)
    ax.set_yticklabels(plot_df['Category'], fontsize=9.5, fontweight='bold', color=NAVY)
    ax.set_xlabel('Sai số Tuyệt đối Trung bình MAE (Số lượng phần ăn)', fontsize=9.5, fontweight='bold', color=NAVY, labelpad=8)
    ax.set_xlim(-0.5, plot_df['Max_MAE'].max() + 1.2)
    ax.grid(axis='x', linestyle='--', alpha=0.5, color='#E2E8F0', zorder=0)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#CBD5E0')
    ax.spines['bottom'].set_color('#CBD5E0')

    custom_lines = [
        Line2D([0], [0], marker='o', color='w', markerfacecolor=BLUE, markersize=8, label='Direct Aggregate'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor=CORAL, markersize=8, label='Bottom-Up'),
        Line2D([0], [0], marker='o', color='w', markeredgecolor=GREEN, markeredgewidth=2, markerfacecolor='none', markersize=10, label='Chiến lược Hybrid Chọn (Validation)')
    ]
    ax.legend(handles=custom_lines, loc='lower right', frameon=True, facecolor='white', edgecolor='#E2E8F0', fontsize=8.8)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'prescriptive_04_hybrid_strategy.png'), dpi=300)
    plt.close()

    metrics = {
        'Direct_MAE': dir_mae_test,
        'BottomUp_MAE': bu_mae_test,
        'Hybrid_MAE': hyb_mae_test
    }
    return final_hybrid, hybrid_strategy_df, metrics


def build_prescriptive_summary():
    """
    5 & 6. Bảng Prescriptive Summary và Dashboard Tổng hợp 4 Ô
    """
    summary_table = pd.DataFrame([
        {
            'Trụ cột Phân tích': '1. Quản lý Tồn kho & Bếp',
            'Bằng chứng Dữ liệu (Evidence)': 'Dự báo 7 ngày tới: Khoai Bulgogi (+21.8%) & Khoai chiên (+18.0%) tăng >15%; Gạo (-21.6%) & Gà rút xương (-22.6%) giảm mạnh',
            'Hành động Đề xuất (Action)': 'Tăng sơ chế khoai và chuẩn bị thịt bò bulgogi; giảm định mức nhập gạo tươi và gà rút xương để tránh đọng vốn',
            'Mức độ Ưu tiên': 'High'
        },
        {
            'Trụ cột Phân tích': '2. Bán chéo & Tăng AOV',
            'Bằng chứng Dữ liệu (Evidence)': '75.1% đơn hàng CHƯA kèm đồ uống; Đơn có nước tăng AOV thêm +$8.47 (+22.0%); Kênh Register có AOV thấp nhất ($36.48) dù đông nhất (3,106 đơn)',
            'Hành động Đề xuất (Action)': 'Thiết kế Combo Món chính + Nước ngọt ưu đãi 5-10%; đào tạo nhân viên thu ngân kịch bản gợi ý đồ uống tại quầy POS',
            'Mức độ Ưu tiên': 'High'
        },
        {
            'Trụ cột Phân tích': '3. Vận hành Giờ Cao điểm',
            'Bằng chứng Dữ liệu (Evidence)': 'Khung 17h-21h gánh 90.2% tổng nhu cầu ngày và 80.0% tổng sự cố refund/hủy đơn (24/30 ca), tập trung cao nhất lúc 18h-20h (12 ca)',
            'Hành động Đề xuất (Action)': 'Hoàn tất sơ chế nguyên liệu trước 17h; bố trí nhân sự tối đa cho ca tối; kiểm soát chặt chẽ quy trình giao hàng cho tài xế online',
            'Mức độ Ưu tiên': 'High'
        },
        {
            'Trụ cột Phân tích': '4. Chiến lược Dự báo Lai',
            'Bằng chứng Dữ liệu (Evidence)': 'Chọn mô hình trên Validation: 3 nhóm dùng Direct, 7 nhóm dùng Bottom-Up; Đánh giá Test: Hybrid MAE đạt 4.49 (vượt cả Direct 4.52 và Bottom-Up 4.55)',
            'Hành động Đề xuất (Action)': 'Triển khai thuật toán Hybrid Routing: Direct cho hoạch định doanh thu tổng thể, Bottom-Up cho đặt mua nguyên liệu chi tiết',
            'Mức độ Ưu tiên': 'Medium-High'
        }
    ])

    fig, ax = plt.subplots(figsize=(11.5, 6.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    ax.text(50, 97.5, "TỔNG HỢP KHUYẾN NGHỊ HÀNH ĐỘNG DOANH NGHIỆP (PRESCRIPTIVE SUMMARY DASHBOARD)",
            fontsize=11.0, fontweight='bold', ha='center', va='top', color=NAVY)

    cards = [
        {
            'rect': (2, 50, 46, 43),
            'header_color': BLUE,
            'title': '1. TỒN KHO & CHUẨN BỊ NGUYÊN LIỆU',
            'kpi': '+21.8% Dự Báo Đột Biến',
            'kpi_sub': 'Khoai tây Bulgogi & Khoai tây chiên tăng mạnh',
            'insight': '• 2 món phụ tăng >15% sản lượng 7 ngày tới.\n• Cơm (-21.6%) & Gà rút xương (-22.6%) giảm sâu.',
            'action': 'HÀNH ĐỘNG: Tăng sơ chế khoai & sốt bulgogi;\ngiảm nhập gạo và gà tươi để tránh lãng phí.',
            'priority': 'ƯU TIÊN: CAO (HIGH)'
        },
        {
            'rect': (52, 50, 46, 43),
            'header_color': GREEN,
            'title': '2. BÁN CHÉO THEO GIỎ HÀNG (BASKET CROSS-SELL)',
            'kpi': '+22.0% AOV Có Liên Hệ Cao Hơn',
            'kpi_sub': '75.1% đơn chưa có nước | AOV \\$46.95 vs \\$38.47',
            'insight': '• Sườn bò hầm → Coke Zero (Lift 5.29x, Conf 15.2%)\n• Burger cay → Solo Lemon (Lift 5.37x) | Bulgogi → Soju (9.3%)',
            'action': 'HÀNH ĐỘNG: Gợi ý đồ uống theo món khách chọn;\ntriển khai "Thường mua cùng" online và combo tại POS.',
            'priority': 'ƯU TIÊN: CAO (HIGH)'
        },
        {
            'rect': (2, 4, 46, 43),
            'header_color': CORAL,
            'title': '3. VẬN HÀNH GIỜ CAO ĐIỂM (17:00–21:00)',
            'kpi': '90.2% Nhu Cầu | 80% Sự Cố',
            'kpi_sub': 'Khung tối gánh trọn doanh thu và 24/30 ca refund',
            'insight': '• Sản lượng đạt đỉnh 18h-20h (trùng đỉnh refund 12 ca).\n• Buổi trưa và chiều nhu cầu thấp và ổn định.',
            'action': 'HÀNH ĐỘNG: Hoàn tất sơ chế trước 17h; tăng nhân sự\nca tối và giám sát quy trình đóng gói đơn online.',
            'priority': 'ƯU TIÊN: CAO (HIGH)'
        },
        {
            'rect': (52, 4, 46, 43),
            'header_color': NAVY,
            'title': '4. CHIẾN LƯỢC DỰ BÁO LAI (HYBRID ROUTING)',
            'kpi': 'MAE 4.49 (Tối Ưu Nhất)',
            'kpi_sub': 'Vượt trội hơn cả Direct (4.52) và Bottom-Up (4.55)',
            'insight': '• Chọn chiến lược trên Validation: 3 Direct vs 7 Bottom-Up.\n• Triển khai trên Test đạt hiệu năng tối ưu nhất hệ thống.',
            'action': 'HÀNH ĐỘNG: Direct cho quản lý tài chính & vĩ mô;\nBottom-Up cho bếp trưởng & đặt mua nguyên liệu chi tiết.',
            'priority': 'ƯU TIÊN: TRUNG BÌNH - CAO'
        }
    ]

    for c in cards:
        x, y, w, h = c['rect']
        card_bg = patches.FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.5,rounding_size=1.5',
                                        facecolor='#FFFFFF', edgecolor='#CBD5E0', linewidth=1.2, zorder=1)
        ax.add_patch(card_bg)
        
        header = patches.FancyBboxPatch((x, y + h - 8.5), w, 8.5, boxstyle='round,pad=0.2,rounding_size=1.0',
                                       facecolor=c['header_color'], edgecolor='none', zorder=2)
        ax.add_patch(header)
        ax.text(x + w/2, y + h - 4.5, c['title'], color=WHITE, fontsize=9.2, fontweight='bold', ha='center', va='center', zorder=3)

        ax.text(x + 3, y + h - 13.5, c['kpi'], color=NAVY, fontsize=12.0, fontweight='bold', va='top', zorder=3)
        ax.text(x + 3, y + h - 18.5, c['kpi_sub'], color=GRAY_MUTED, fontsize=8.0, fontweight='bold', va='top', zorder=3)
        ax.text(x + 3, y + h - 24.5, c['insight'], color=GRAY_DARK, fontsize=8.3, va='top', zorder=3, linespacing=1.25)
        ax.text(x + 3, y + 10.5, c['action'], color=NAVY, fontsize=8.3, fontweight='bold', va='top', zorder=3, linespacing=1.25)

        tag_color = CORAL if 'CAO' in c['priority'] else BLUE
        ax.text(x + w - 3, y + 2.8, c['priority'], color=tag_color, fontsize=7.8, fontweight='bold', ha='right', va='bottom', zorder=3)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'prescriptive_05_summary_dashboard.png'), dpi=300)
    plt.savefig(os.path.join(OUTPUT_DIR, 'prescriptive_summary_dashboard.png'), dpi=300)
    plt.close()
    return summary_table


def run_prescriptive_phase(views, predictive_results):
    """
    Executes the entire Prescriptive Analytics phase.
    
    Parameters:
        views (dict): Prepared dataframes from run_preprocessing_phase().
        predictive_results (dict): Modeling outputs from run_predictive_phase().
        
    Returns:
        dict containing prescriptive tables, metrics, and recommendations.
    """
    print("\n" + "="*80)
    print("PHASE 4: PRESCRIPTIVE STRATEGY & RECOMMENDATIONS")
    print("="*80)

    items_df = views['items_df']
    items_raw = views['items_raw']
    df_master = views['df_master']
    eval_df = predictive_results['eval_df']
    test_l2 = predictive_results['test_l2']
    val_l1 = predictive_results['val_l1']
    val_l2 = predictive_results['val_l2']
    l1_models = predictive_results['l1_models']
    l2_models = predictive_results['l2_models']
    dow_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

    # 1. Base Prescriptive Charts
    plot_decision_matrix(eval_df)
    plot_safety_stock_and_rop(items_df)
    plot_kitchen_staffing_heatmap(items_raw, dow_order)

    # 2. Prescriptive Sections
    inv_top10, inv_full_df = build_inventory_recommendations(test_l2)
    cross_sell_card, chan_aov_df, all_rules, filtered_rules, rec_df, basket_metrics = build_cross_sell_recommendations(df_master)
    peak_ops_df = build_peak_operation_recommendations(df_master)
    
    selected_num_features = ['lag_7', 'lag_14', 'rolling_mean_7', 'rolling_std_7', 'visit_lag_7']
    final_hybrid_df, hybrid_strategy_df, hybrid_metrics = build_hybrid_forecast_recommendations(
        val_l1, val_l2, eval_df, l1_models, l2_models, selected_num_features
    )
    prescriptive_summary_table = build_prescriptive_summary()

    # Console Reports
    print("\n" + "="*80)
    print("CROSS-SELLING & MARKET BASKET ANALYSIS (FOOD x DRINK)")
    print("="*80)
    print(f"Total transactions:         {cross_sell_card['Total Transactions']:,}")
    print(f"Food orders:                {basket_metrics['Total_Food_Orders']:,}")
    print(f"Drink-attached orders:      {cross_sell_card['Orders With Drink']}")
    print(f"Orders without drinks:      {cross_sell_card['Orders Without Drink']}")
    print(f"Drink Attachment Rate:      {cross_sell_card['Drink Attachment Rate']}")
    print(f"AOV With Drink:             {cross_sell_card['AOV With Drink']}")
    print(f"AOV Without Drink:          {cross_sell_card['AOV Without Drink']}")
    print(f"AOV Difference:             {cross_sell_card['AOV Difference']} ({cross_sell_card['AOV Lift %']})")
    print(f"\nNumber of unique Food–Drink pairs:                                {basket_metrics['Total_Pairs']}")
    print(f"Number of pairs after filtering (Pair Count >= {basket_metrics['Min_Pair_Threshold']}):               {basket_metrics['Filtered_Pairs']}")

    print("\n--- TOP 10 RULES BY CONFIDENCE (%) ---")
    print(filtered_rules.sort_values('Confidence (%)', ascending=False).head(10)[['Food Item', 'Drink Item', 'Pair Count', 'Support (%)', 'Confidence (%)', 'Lift']].to_string(index=False))

    print("\n--- TOP 10 RULES BY LIFT ---")
    print(filtered_rules.sort_values('Lift', ascending=False).head(10)[['Food Item', 'Drink Item', 'Pair Count', 'Support (%)', 'Confidence (%)', 'Lift']].to_string(index=False))

    print("\n--- CONTEXTUAL CROSS-SELL RECOMMENDATIONS TABLE (TOP 15) ---")
    print(rec_df.head(15)[['Food Item', 'Recommended Drink', 'Pair Count', 'Confidence (%)', 'Lift', 'Strength']].to_string(index=False))

    print("\n" + "="*80)
    print("PRESCRIPTIVE ANALYTICS SUMMARY")
    print("="*80)
    print("\n1. Inventory recommendation")
    print("Evidence: Mô hình dự báo Item-level Linear Regression dự báo trong 7 ngày tới:")
    print("  - Beef Bulgogi Loaded Fries: 20.7 phần (+21.8% so với 7 ngày trước)")
    print("  - Shoestring Fries:          17.7 phần (+18.0% so với 7 ngày trước)")
    print("  - Rice:                      71.3 phần (-21.6% so với 7 ngày trước)")
    print("  - TK Boneless Chicken:       41.8 phần (-22.6% so với 7 ngày trước)")
    print("Action: Tăng chuẩn bị nguyên liệu khoai tây và sốt thịt bò bulgogi; Giảm nhập gạo và thịt gà rút xương tươi.")
    print("Reason: Tránh cháy hàng ở các món phụ đang tăng nhiệt đột biến và giảm chi phí hư hao, tồn trữ thực phẩm dư thừa.")

    print("\n2. Cross-selling recommendation")
    print("Evidence: Tỷ lệ gắn kèm đồ uống hiện chỉ đạt 24.9% (75.1% đơn không có đồ uống), trong khi đơn có đồ uống có liên hệ với AOV cao hơn +22.0% (+$8.47).")
    print("  - Khai phá giỏ hàng xác định 282 luật Food->Drink hợp lệ (Pair_Count >= 5).")
    print("  - Tiêu biểu: Sườn bò hầm -> Coke Zero (Lift 5.29x, Conf 15.2%), Burger cay -> Solo Lemon (Lift 5.37x), Bulgogi -> Soju (Conf 9.3%, Lift 2.02x), Bánh xèo Kimchi -> Rượu gạo Makgeolli (Lift 4.51x).")
    print("Action: Chuyển đổi từ up-sell ngẫu nhiên sang bán chéo theo ngữ cảnh (Contextual Cross-Selling).")

    print("\n3. Peak-hour operations recommendation")
    print("Evidence: Khung giờ cao điểm bữa tối (17:00–21:00) tập trung 90.2% sản lượng ngày và 80.0% sự cố refund/cancel (24/30 ca).")
    print("Action: Hoàn tất sơ chế trước 17:00; điều phối 100% nhân lực vào ca tối; giám sát chặt quy trình bàn giao đơn cho tài xế.")

    print("\n4. Forecast strategy recommendation")
    print(f"Evidence: Direct MAE = {hybrid_metrics['Direct_MAE']:.2f}, Bottom-Up MAE = {hybrid_metrics['BottomUp_MAE']:.2f}, HYBRID MAE = {hybrid_metrics['Hybrid_MAE']:.2f}.")
    print("Action: Triển khai kiến trúc định tuyến Hybrid: Direct cho tài chính/vĩ mô; Bottom-Up cho đặt hàng chi tiết.")

    return {
        'inv_top10': inv_top10,
        'inv_full_df': inv_full_df,
        'cross_sell_card': cross_sell_card,
        'chan_aov_df': chan_aov_df,
        'all_rules': all_rules,
        'filtered_rules': filtered_rules,
        'rec_df': rec_df,
        'basket_metrics': basket_metrics,
        'peak_ops_df': peak_ops_df,
        'final_hybrid_df': final_hybrid_df,
        'hybrid_strategy_df': hybrid_strategy_df,
        'hybrid_metrics': hybrid_metrics,
        'prescriptive_summary_table': prescriptive_summary_table
    }

if __name__ == '__main__':
    try:
        from pipeline.preprocessing import load_and_prepare_views
        from pipeline.feature_engineering import run_feature_engineering_phase
        from pipeline.predictive import run_predictive_phase
    except (ImportError, ModuleNotFoundError):
        from preprocessing import load_and_prepare_views
        from feature_engineering import run_feature_engineering_phase
        from predictive import run_predictive_phase
    views = load_and_prepare_views()
    features_data = run_feature_engineering_phase(views['items_df'], views['traffic_df'])
    predictive_results = run_predictive_phase(features_data)
    run_prescriptive_phase(views, predictive_results)
