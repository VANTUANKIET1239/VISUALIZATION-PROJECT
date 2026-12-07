"""
Feature Engineering Module: Multi-Level Time Series Feature Construction & Train/Val/Test Split
Constructs:
- Level 1 (Date x Category) feature grid with strict autoregressive & rolling statistics.
- Level 2 (Date x Category x Item Name) feature grid.
- Chronological 70% Train / 15% Validation / 15% Test time-series split.
- Chart 16: Correlation Heatmap on Training set.
- Reusable scikit-learn Pipeline builder with ColumnTransformer.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import TimeSeriesSplit

try:
    from pipeline.config import OUTPUT_DIR, set_chart_title
except (ImportError, ModuleNotFoundError):
    from config import OUTPUT_DIR, set_chart_title


def build_pipeline(model, cat_cols, num_cols):
    """
    Constructs an end-to-end scikit-learn Pipeline with One-Hot Encoding
    for categorical features and StandardScaler for numerical features.
    """
    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), cat_cols),
            ('num', StandardScaler(), num_cols)
        ]
    )
    return Pipeline([
        ('prep', preprocessor),
        ('model', model)
    ])


def run_feature_engineering_phase(items_df, traffic_df):
    """
    Executes Feature Engineering for Level 1 & Level 2 grids, performs chronological splitting,
    and produces the feature correlation heatmap (Chart 16).
    
    Returns:
        dict containing:
            'train_l1', 'val_l1', 'test_l1', 'train_val_l1',
            'train_l2', 'val_l2', 'test_l2', 'train_val_l2',
            'candidate_features', 'selected_num_features',
            'tscv', 'build_pipeline'
    """
    print("\nPhase 3: Multi-Level Feature Engineering & Chronological Splitting...")

    all_dates = pd.date_range(items_df['Date'].min(), items_df['Date'].max(), freq='D')
    all_categories = sorted([c for c in items_df['Category'].unique() if c != 'Custom Amount'])
    all_items = sorted(items_df[items_df['Category'] != 'Custom Amount']['Menu_Item_Name'].unique())

    # -------------------------------------------------------------------------
    # 0. Engineer Lagged Traffic Features (Eliminate Look-Ahead Data Leakage)
    # -------------------------------------------------------------------------
    traffic_grid = pd.DataFrame({'Date': all_dates})
    traffic_full = pd.merge(traffic_grid, traffic_df[['Date', 'Visits', 'Uniques']], on='Date', how='left').fillna(0)
    traffic_full = traffic_full.sort_values('Date').reset_index(drop=True)

    traffic_full['visit_lag_1'] = traffic_full['Visits'].shift(1).fillna(0)
    traffic_full['visit_lag_7'] = traffic_full['Visits'].shift(7).fillna(0)
    traffic_full['unique_lag_1'] = traffic_full['Uniques'].shift(1).fillna(0)
    traffic_full['unique_lag_7'] = traffic_full['Uniques'].shift(7).fillna(0)

    # -------------------------------------------------------------------------
    # 1. Level 1 Feature Engineering (Date x Category -> Qty)
    # -------------------------------------------------------------------------
    grid_l1 = pd.MultiIndex.from_product([all_dates, all_categories], names=['Date', 'Category']).to_frame().reset_index(drop=True)
    daily_cat_agg = items_df[items_df['Category'] != 'Custom Amount'].groupby(['Date', 'Category'])['Qty'].sum().reset_index()

    df_l1 = pd.merge(grid_l1, daily_cat_agg, on=['Date', 'Category'], how='left').fillna({'Qty': 0})
    df_l1 = pd.merge(df_l1, traffic_full[['Date', 'visit_lag_1', 'visit_lag_7', 'unique_lag_1', 'unique_lag_7']], on='Date', how='left').fillna(0)
    df_l1 = df_l1.sort_values(['Category', 'Date']).reset_index(drop=True)

    df_l1['Day_of_Week'] = df_l1['Date'].dt.dayofweek
    df_l1['Is_Weekend'] = df_l1['Day_of_Week'].isin([5, 6]).astype(int)

    for lag in range(1, 8):
        df_l1[f'lag_{lag}'] = df_l1.groupby('Category')['Qty'].shift(lag)
    df_l1['lag_14'] = df_l1.groupby('Category')['Qty'].shift(14)

    df_l1['rolling_mean_3'] = df_l1.groupby('Category')['Qty'].transform(lambda x: x.shift(1).rolling(3, min_periods=1).mean())
    df_l1['rolling_mean_7'] = df_l1.groupby('Category')['Qty'].transform(lambda x: x.shift(1).rolling(7, min_periods=1).mean())
    df_l1['rolling_std_7'] = df_l1.groupby('Category')['Qty'].transform(lambda x: x.shift(1).rolling(7, min_periods=1).std()).fillna(0)

    df_l1_clean = df_l1.dropna().sort_values(['Date', 'Category']).reset_index(drop=True)

    # -------------------------------------------------------------------------
    # 2. Level 2 Feature Engineering (Date x Category x Item Name -> Qty)
    # -------------------------------------------------------------------------
    item_cat_map = items_df[items_df['Category'] != 'Custom Amount'][['Menu_Item_Name', 'Category']].drop_duplicates()
    item_cat_map.rename(columns={'Menu_Item_Name': 'Item Name'}, inplace=True)

    grid_l2 = pd.MultiIndex.from_product([all_dates, all_items], names=['Date', 'Item Name']).to_frame().reset_index(drop=True)
    grid_l2 = pd.merge(grid_l2, item_cat_map, on='Item Name', how='left')

    daily_item_agg = items_df[items_df['Category'] != 'Custom Amount'].groupby(['Date', 'Menu_Item_Name'])['Qty'].sum().reset_index()
    daily_item_agg.rename(columns={'Menu_Item_Name': 'Item Name'}, inplace=True)

    df_l2 = pd.merge(grid_l2, daily_item_agg, on=['Date', 'Item Name'], how='left').fillna({'Qty': 0})
    df_l2 = pd.merge(df_l2, traffic_full[['Date', 'visit_lag_1', 'visit_lag_7', 'unique_lag_1', 'unique_lag_7']], on='Date', how='left').fillna(0)
    df_l2 = df_l2.sort_values(['Item Name', 'Date']).reset_index(drop=True)

    df_l2['Day_of_Week'] = df_l2['Date'].dt.dayofweek
    df_l2['Is_Weekend'] = df_l2['Day_of_Week'].isin([5, 6]).astype(int)

    for lag in range(1, 8):
        df_l2[f'lag_{lag}'] = df_l2.groupby(['Category', 'Item Name'])['Qty'].shift(lag)
    df_l2['lag_14'] = df_l2.groupby(['Category', 'Item Name'])['Qty'].shift(14)

    df_l2['rolling_mean_3'] = df_l2.groupby(['Category', 'Item Name'])['Qty'].transform(lambda x: x.shift(1).rolling(3, min_periods=1).mean())
    df_l2['rolling_mean_7'] = df_l2.groupby(['Category', 'Item Name'])['Qty'].transform(lambda x: x.shift(1).rolling(7, min_periods=1).mean())
    df_l2['rolling_std_7'] = df_l2.groupby(['Category', 'Item Name'])['Qty'].transform(lambda x: x.shift(1).rolling(7, min_periods=1).std()).fillna(0)

    df_l2_clean = df_l2.dropna().sort_values(['Date', 'Category', 'Item Name']).reset_index(drop=True)

    # -------------------------------------------------------------------------
    # 3. Chronological Time-Based Split (70% Train / 15% Val / 15% Test)
    # -------------------------------------------------------------------------
    unique_dates = df_l1_clean['Date'].drop_duplicates().sort_values().reset_index(drop=True)
    n_dates = len(unique_dates)
    n_train = int(n_dates * 0.70)
    n_val = int(n_dates * 0.15)
    n_test = n_dates - n_train - n_val

    train_dates = unique_dates[:n_train]
    val_dates = unique_dates[n_train:n_train + n_val]
    test_dates = unique_dates[n_train + n_val:]

    train_l1 = df_l1_clean[df_l1_clean['Date'].isin(train_dates)].copy()
    val_l1 = df_l1_clean[df_l1_clean['Date'].isin(val_dates)].copy()
    test_l1 = df_l1_clean[df_l1_clean['Date'].isin(test_dates)].copy()
    train_val_l1 = pd.concat([train_l1, val_l1], ignore_index=True)

    train_l2 = df_l2_clean[df_l2_clean['Date'].isin(train_dates)].copy()
    val_l2 = df_l2_clean[df_l2_clean['Date'].isin(val_dates)].copy()
    test_l2 = df_l2_clean[df_l2_clean['Date'].isin(test_dates)].copy()
    train_val_l2 = pd.concat([train_l2, val_l2], ignore_index=True)

    print(f"Train period:      {train_dates.min().strftime('%Y-%m-%d')} to {train_dates.max().strftime('%Y-%m-%d')} | Dates: {len(train_dates)} | L1 rows: {len(train_l1):,} | L2 rows: {len(train_l2):,}")
    print(f"Validation period: {val_dates.min().strftime('%Y-%m-%d')} to {val_dates.max().strftime('%Y-%m-%d')} | Dates: {len(val_dates)} | L1 rows: {len(val_l1):,} | L2 rows: {len(val_l2):,}")
    print(f"Test period:       {test_dates.min().strftime('%Y-%m-%d')} to {test_dates.max().strftime('%Y-%m-%d')} | Dates: {len(test_dates)} | L1 rows: {len(test_l1):,} | L2 rows: {len(test_l2):,}")

    candidate_features = [
        'lag_1', 'lag_2', 'lag_3', 'lag_4', 'lag_5', 'lag_6', 'lag_7', 'lag_14',
        'rolling_mean_3', 'rolling_mean_7', 'rolling_std_7',
        'visit_lag_1', 'visit_lag_7', 'unique_lag_1', 'unique_lag_7',
        'Day_of_Week', 'Is_Weekend'
    ]

    selected_num_features = ['lag_7', 'lag_14', 'rolling_mean_7', 'rolling_std_7', 'visit_lag_7']
    tscv = TimeSeriesSplit(n_splits=3)

    # -------------------------------------------------------------------------
    # Chart 16: Correlation Heatmap (Train Set Only - 17 Candidates + Qty)
    # -------------------------------------------------------------------------
    corr_matrix = train_l1[candidate_features + ['Qty']].corr()
    fig, ax = plt.subplots(figsize=(12.0, 10.0))
    sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', vmin=-1, vmax=1, center=0, ax=ax, linewidths=0.5, annot_kws={'fontsize': 7.5})
    set_chart_title(ax, "Ma trận Tương quan Tuyến tính (Pearson Correlation) giữa 17 Biến Dự báo và Sản lượng Qty")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '16_feature_correlation_heatmap.png'), dpi=300)
    plt.close()

    return {
        'train_l1': train_l1,
        'val_l1': val_l1,
        'test_l1': test_l1,
        'train_val_l1': train_val_l1,
        'train_l2': train_l2,
        'val_l2': val_l2,
        'test_l2': test_l2,
        'train_val_l2': train_val_l2,
        'candidate_features': candidate_features,
        'selected_num_features': selected_num_features,
        'tscv': tscv,
        'build_pipeline': build_pipeline
    }

if __name__ == '__main__':
    try:
        from pipeline.preprocessing import load_and_prepare_views
    except (ImportError, ModuleNotFoundError):
        from preprocessing import load_and_prepare_views
    views = load_and_prepare_views()
    run_feature_engineering_phase(views['items_df'], views['traffic_df'])
