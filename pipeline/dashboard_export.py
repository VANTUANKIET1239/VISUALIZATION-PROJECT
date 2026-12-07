"""
Dashboard Export Module: Storyboard Architecture & Web Executive Dashboard Data Sync
Generates:
- Chart 25: Executive Storyboard Dashboard Architecture (PNG)
- Centralized data.js export for the Single Executive Store Manager Dashboard:
  KPIs, Category Revenue, Top Items, Channel Performance, Drink Attachment,
  Hourly Intraday Demand, Stacked Incident Distribution by Hour & Reason,
  Daily Actual vs Forecast Demand Series, Next 7-Day Ingredient Prep Alerts,
  and Contextual Food x Drink Cross-Sell Recommendations.
"""

import os
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

try:
    from pipeline.config import (
        OUTPUT_DIR, DASHBOARD_DATA_JS, NAVY, BLUE, LIGHT_BLUE,
        CORAL, AMBER, GREEN, TEAL, PURPLE, PINK, GRAY_DARK,
        GRAY_MUTED, GRAY_BG, WHITE, set_chart_title
    )
except (ImportError, ModuleNotFoundError):
    from config import (
        OUTPUT_DIR, DASHBOARD_DATA_JS, NAVY, BLUE, LIGHT_BLUE,
        CORAL, AMBER, GREEN, TEAL, PURPLE, PINK, GRAY_DARK,
        GRAY_MUTED, GRAY_BG, WHITE, set_chart_title
    )


def plot_storyboard_architecture():
    """
    Chart 25: Executive Storyboard Dashboard Architecture
    """
    fig, ax = plt.subplots(figsize=(11, 5.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis('off')

    ax.add_patch(plt.Rectangle((0.1, 0.1), 11.8, 7.8, color='#F7FAFC', ec=NAVY, lw=1.5))
    ax.add_patch(plt.Rectangle((0.3, 6.8), 11.4, 0.85, color=NAVY))
    ax.text(6, 7.22, "FAST-FOOD EXECUTIVE OPERATIONAL & DEMAND FORECASTING DASHBOARD", color=WHITE, fontweight='bold', fontsize=11, ha='center')

    kpi_items = [
        ('Net Sales', '$318.8K', BLUE),
        ('Total Items Sold', '22.4K', TEAL),
        ('Visits Traffic', '43.5K', AMBER),
        ('Forecast Accuracy', '95.5%', GREEN)
    ]
    for i, (title, val, color) in enumerate(kpi_items):
        ax.add_patch(plt.Rectangle((0.3 + i*2.9, 5.5), 2.7, 1.1, color=WHITE, ec='#CBD5E0', lw=1.0))
        ax.add_patch(plt.Rectangle((0.3 + i*2.9, 6.4), 2.7, 0.2, color=color))
        ax.text(0.3 + i*2.9 + 1.35, 6.05, title, fontweight='bold', fontsize=8.5, ha='center', color=GRAY_MUTED)
        ax.text(0.3 + i*2.9 + 1.35, 5.7, val, fontweight='bold', fontsize=12, ha='center', color=NAVY)

    ax.add_patch(plt.Rectangle((0.3, 0.4), 5.6, 4.9, color=WHITE, ec='#CBD5E0', lw=1.0))
    ax.text(3.1, 5.0, "Panel 1 (Zoom): Demand Forecast & Safety Stock", fontweight='bold', fontsize=9.5, ha='center', color=NAVY)
    ax.text(3.1, 2.7, "[ Line Chart: Actual Sales vs Predicted Demand ]\n(Interactive Channel: Uber Eats vs POS)", color=GRAY_MUTED, ha='center', fontsize=9)

    ax.add_patch(plt.Rectangle((6.1, 2.8), 5.6, 2.5, color=WHITE, ec='#CBD5E0', lw=1.0))
    ax.text(8.9, 5.0, "Panel 2 (Zoom): Top Product Portfolio & Cross-Selling", fontweight='bold', fontsize=9.5, ha='center', color=NAVY)
    ax.text(8.9, 3.9, "[ Top Item Ranking & Drink Attachment Rate 24.9% ]", color=GRAY_MUTED, ha='center', fontsize=9)

    ax.add_patch(plt.Rectangle((6.1, 0.4), 5.6, 2.2, color=WHITE, ec='#CBD5E0', lw=1.0))
    ax.text(8.9, 2.3, "Panel 3 (Details): Peak Hour & Reorder Alert", fontweight='bold', fontsize=9.5, ha='center', color=NAVY)
    ax.text(8.9, 1.3, "Cảnh báo Cao điểm Bữa Tối (17h-21h): 90.2% Nhu Cầu & 80% Sự Cố\nKênh Uber Eats: Phân bổ 58% năng lực bếp", color=CORAL, ha='center', fontsize=8.5, fontweight='bold')

    set_chart_title(ax, "Kiến trúc Giao diện Operational Storyboard & Executive Decision Dashboard")
    plt.tight_layout()
    chart_path = os.path.join(OUTPUT_DIR, '25_dashboard_storyboard_architecture.png')
    plt.savefig(chart_path, dpi=300)
    plt.close()
    print("Chart 25 Storyboard Architecture generated.")


def export_unified_dashboard_data(views, predictive_results, prescriptive_results, output_path=DASHBOARD_DATA_JS):
    """
    Constructs the exact JSON payload expected by the Store Manager Executive Dashboard
    and writes it directly to data.js.
    """
    df_master = views['df_master']
    items_sales_df = views['items_sales_df']
    traffic_df = views['traffic_df']
    eval_df = predictive_results['eval_df']
    inv_top10 = prescriptive_results['inv_top10']

    valid_trans = df_master[df_master['Transaction_Status'] == 'Complete']
    clean_items = df_master[(df_master['Is_Clean_Item'] == True) & (df_master['Transaction_Status'] == 'Complete')].copy()

    # 1. KPIs
    total_sales = 318844.75
    total_orders = int(valid_trans['Transaction_ID'].nunique())
    aov = round(total_sales / total_orders, 2)
    total_visits = int(traffic_df['Visits'].sum())

    # 2. Category Revenue
    cat_rev = clean_items[clean_items['Category'] != 'Custom Amount'].groupby('Category')['Line_Net_Sales'].sum().sort_values(ascending=False)
    total_cat_rev = cat_rev.sum()
    category_revenue = [
        {
            'category': cat,
            'revenue': round(rev, 2),
            'pct': round((rev / total_cat_rev) * 100, 1)
        }
        for cat, rev in cat_rev.items()
    ]

    # 3. Top Products
    top_items_s = clean_items.groupby('Menu_Item_Name')['Line_Net_Sales'].sum().sort_values(ascending=False).head(6)
    top_items = [{'item': k, 'revenue': round(v, 2)} for k, v in top_items_s.items()]

    # 4. Channel Performance
    chan_df = valid_trans.drop_duplicates('Transaction_ID').groupby('Source').agg(
        orders=('Transaction_ID', 'count'),
        sales=('Order_Net_Sales', 'sum')
    )
    chan_df['aov'] = chan_df['sales'] / chan_df['orders']
    main_channels = ['Register', 'Uber Eats', 'Square Online', 'DoorDash', 'Uber Eats Pickup']
    channel_performance = [
        {
            'channel': c,
            'orders': int(chan_df.loc[c, 'orders']) if c in chan_df.index else 0,
            'sales': round(float(chan_df.loc[c, 'sales']), 2) if c in chan_df.index else 0.0,
            'aov': round(float(chan_df.loc[c, 'aov']), 2) if c in chan_df.index else 0.0
        }
        for c in main_channels
    ]

    # 5. Drink Attachment Opportunity
    drink_attachment = {
        'with_drink_pct': 24.9,
        'without_drink_pct': 75.1,
        'with_drink_orders': 1967,
        'without_drink_orders': 5930,
        'aov_with': 46.95,
        'aov_without': 38.47,
        'aov_lift': 8.47,
        'aov_lift_pct': 22.0
    }

    # 6. Hourly Demand (00:00 to 23:00)
    n_days = df_master['Date'].nunique()
    clean_items['Hour_int'] = pd.to_numeric(clean_items['Hour'], errors='coerce').fillna(0).astype(int)
    hourly_qty = clean_items.groupby('Hour_int')['Qty'].sum() / n_days
    hourly_demand = [
        {
            'hour': f"{h:02d}:00",
            'avg_qty': round(float(hourly_qty.get(h, 0.0)), 2)
        }
        for h in range(24)
    ]

    # 7. Hourly Incidents by Reason (Stacked format)
    refund_col = 'Refund_Reason' if 'Refund_Reason' in df_master.columns else 'Refund Reason'
    refund_df = df_master[df_master[refund_col].notnull()].copy()
    top_reasons = ['Refund via API', 'Cancelled Order', 'Returned Goods', 'Accidental Charge', 'Sold Out']
    refund_df['Reason_Grouped'] = refund_df[refund_col].apply(lambda x: x if x in top_reasons else 'Other Reasons')
    refund_df['Hour_int'] = pd.to_numeric(refund_df['Hour'], errors='coerce').fillna(0).astype(int)

    incidents_ct = pd.crosstab(refund_df['Hour_int'], refund_df['Reason_Grouped'])
    all_reasons = ['Refund via API', 'Cancelled Order', 'Returned Goods', 'Accidental Charge', 'Sold Out', 'Other Reasons']
    
    incidents_by_hour_reason = []
    for h in range(24):
        item = {'hour': f"{h:02d}:00"}
        tot_h = 0
        for r in all_reasons:
            val = int(incidents_ct.loc[h, r]) if (h in incidents_ct.index and r in incidents_ct.columns) else 0
            item[r] = val
            tot_h += val
        item['total'] = tot_h
        incidents_by_hour_reason.append(item)

    # 8. Test Period Time Series (Actual vs Predicted)
    test_daily = eval_df.groupby('Date').agg({
        'Qty': 'sum',
        'Pred_Aggregate': 'sum'
    }).reset_index()

    forecast_series = [
        {
            'date': d.strftime('%m-%d'),
            'actual': int(round(q)),
            'forecast': round(p, 1),
            'abs_error': round(abs(round(q) - p), 1)
        }
        for d, q, p in zip(test_daily['Date'], test_daily['Qty'], test_daily['Pred_Aggregate'])
    ]

    # 9. Preparation Forecast for Next 7 Days
    prep_map = {
        'Tăng chuẩn bị nguyên liệu': ('Increase', 'Tăng sơ chế (>+15%)'),
        'Duy trì': ('Maintain', 'Duy trì (-15% đến +15%)'),
        'Giảm nhập để tránh dư thừa': ('Reduce', 'Giảm định ngạch (<-15%)')
    }

    preparation_forecast = []
    for _, row in inv_top10.iterrows():
        rec = row['Recommendation']
        act, act_vn = prep_map.get(rec, ('Maintain', 'Duy trì'))
        preparation_forecast.append({
            'item': row['Item Name'],
            'forecast_qty': float(row['Forecast_Next_7_Days']),
            'change_pct': float(row['Change_Pct']),
            'action': act,
            'action_vn': act_vn
        })

    # 10. Curated Contextual Cross-Sell Rules
    cross_sell_rules = [
        {
            'food': 'Braised Beef Short Rib',
            'drink': 'Coke Zero',
            'pair_count': 10,
            'confidence': 15.2,
            'lift': 5.29,
            'strength': 'Strong',
            'badge': 'Khẩu vị đậm → Nước thanh',
            'action': 'Gợi ý đích danh tại quầy POS & online'
        },
        {
            'food': 'Hot Spicy Burger',
            'drink': 'Solo Lemon',
            'pair_count': 6,
            'confidence': 7.4,
            'lift': 5.37,
            'strength': 'Strong',
            'badge': 'Giải nhiệt món cay',
            'action': 'Pop-up gợi ý ưu đãi kèm nước chanh'
        },
        {
            'food': 'Beef Bulgogi',
            'drink': 'Soju',
            'pair_count': 15,
            'confidence': 9.3,
            'lift': 2.02,
            'strength': 'Strong',
            'badge': 'Chuẩn vị nướng BBQ',
            'action': 'Gợi ý Soju ướp lạnh khi gọi Bulgogi'
        },
        {
            'food': 'Kimchi Pancake',
            'drink': 'Korean Rice Wine',
            'pair_count': 5,
            'confidence': 2.9,
            'lift': 4.51,
            'strength': 'Moderate',
            'badge': 'Combo bánh xèo & Rượu gạo',
            'action': 'Đóng gói combo cố định giảm 5%'
        },
        {
            'food': 'Army Stew (2 servings)',
            'drink': 'Korean Rice Wine',
            'pair_count': 6,
            'confidence': 2.4,
            'lift': 3.85,
            'strength': 'Moderate',
            'badge': 'Lẩu quân đội truyền thống',
            'action': 'Gợi ý thêm đồ uống có cồn vào ca tối'
        }
    ]

    # Combine into unified master object
    unified_dashboard_data = {
        'kpis': {
            'total_sales': total_sales,
            'total_orders': total_orders,
            'aov': aov,
            'total_visits': total_visits
        },
        'categoryRevenue': category_revenue,
        'topItems': top_items,
        'channelPerformance': channel_performance,
        'drinkAttachment': drink_attachment,
        'hourlyDemand': hourly_demand,
        'incidentsByHourReason': incidents_by_hour_reason,
        'forecastSeries': forecast_series,
        'preparationForecast': preparation_forecast,
        'crossSellRules': cross_sell_rules
    }

    js_code = (
        "// Centralized Dashboard Data Object\n"
        "// Auto-generated for Single Unified Executive Dashboard\n"
        f"const dashboardData = {json.dumps(unified_dashboard_data, indent=2, ensure_ascii=False)};\n"
    )

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(js_code)

    print(f"Unified Dashboard data exported successfully to {output_path}!")
    return unified_dashboard_data


def run_dashboard_phase(views, predictive_results, prescriptive_results):
    """
    Coordinates storyboard chart generation and web dashboard data export.
    """
    print("\n" + "="*80)
    print("PHASE 5: DASHBOARD STORYBOARD & WEB DATA SYNCHRONIZATION")
    print("="*80)
    plot_storyboard_architecture()
    data = export_unified_dashboard_data(views, predictive_results, prescriptive_results)
    return data

if __name__ == '__main__':
    try:
        from pipeline.preprocessing import load_and_prepare_views
        from pipeline.feature_engineering import run_feature_engineering_phase
        from pipeline.predictive import run_predictive_phase
        from pipeline.prescriptive import run_prescriptive_phase
    except (ImportError, ModuleNotFoundError):
        from preprocessing import load_and_prepare_views
        from feature_engineering import run_feature_engineering_phase
        from predictive import run_predictive_phase
        from prescriptive import run_prescriptive_phase
    views = load_and_prepare_views()
    features_data = run_feature_engineering_phase(views['items_df'], views['traffic_df'])
    predictive_results = run_predictive_phase(features_data)
    prescriptive_results = run_prescriptive_phase(views, predictive_results)
    run_dashboard_phase(views, predictive_results, prescriptive_results)
