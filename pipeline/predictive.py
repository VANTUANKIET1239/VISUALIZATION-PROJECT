"""
Predictive Modeling Module: Algorithm Tuning, Multi-Level Benchmark & Diagnostics
Implements:
- Level 1 Hyperparameter Tuning (TimeSeriesSplit GridSearchCV for LR, DT, RF, GB).
- Feature Selection Scenario Evaluation (Full 17 vs Selected 5) -> Charts 47, 48.
- Validation Benchmarking (MAE, RMSE, R2) -> Charts 37, 38, 39.
- Level 2 Multi-Algorithm Item Tuning & Bottom-Up Aggregation -> Charts 37b/52, 53.
- Retraining on Train + Val, Evaluation on Chronological Test Set -> Table comparison.
- Error Diagnostics: Overlay 40, Line 17, Scatter 18, Boxplot 19, Metrics 20, Dumbbell 50,
  Error Heatmaps (MAE 21, WAPE 51), Residuals vs Fitted 31, Histogram 32, Normal P-P 33.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import scipy.stats as stats
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import GridSearchCV
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

try:
    from pipeline.config import (
        OUTPUT_DIR, NAVY, BLUE, LIGHT_BLUE, CORAL, AMBER, GREEN,
        TEAL, PURPLE, PINK, GRAY_DARK, GRAY_MUTED, GRAY_BG, WHITE,
        apply_academic_style, set_chart_title
    )
except (ImportError, ModuleNotFoundError):
    from config import (
        OUTPUT_DIR, NAVY, BLUE, LIGHT_BLUE, CORAL, AMBER, GREEN,
        TEAL, PURPLE, PINK, GRAY_DARK, GRAY_MUTED, GRAY_BG, WHITE,
        apply_academic_style, set_chart_title
    )


def run_predictive_phase(features_data):
    """
    Runs the multi-level predictive modeling phase, including model tuning,
    validation benchmarking, item-level algorithm comparison, test evaluation,
    and diagnostic visualization.
    
    Parameters:
        features_data (dict): Output from run_feature_engineering_phase().
        
    Returns:
        dict containing model evaluation dataframes and metrics for prescriptive analytics.
    """
    train_l1 = features_data['train_l1']
    val_l1 = features_data['val_l1']
    test_l1 = features_data['test_l1']
    train_val_l1 = features_data['train_val_l1']

    train_l2 = features_data['train_l2']
    val_l2 = features_data['val_l2']
    test_l2 = features_data['test_l2']
    train_val_l2 = features_data['train_val_l2']

    candidate_features = features_data['candidate_features']
    selected_num_features = features_data['selected_num_features']
    tscv = features_data['tscv']
    build_pipeline = features_data['build_pipeline']
    dow_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

    print("\n" + "="*80)
    print("PHASE 3: MULTI-LEVEL PREDICTIVE REGRESSION & MODEL DIAGNOSTICS")
    print("="*80)

    # -------------------------------------------------------------------------
    # 1. LEVEL 1 HYPERPARAMETER TUNING (TRAIN SET)
    # -------------------------------------------------------------------------
    print("\nHyperparameter Tuning with TimeSeriesSplit GridSearchCV on Train...")
    l1_models = {}

    # 1. Linear Regression
    pipe_lr = build_pipeline(LinearRegression(), ['Category'], selected_num_features)
    pipe_lr.fit(train_l1[['Category'] + selected_num_features], train_l1['Qty'])
    l1_models['Linear Regression'] = {'pipe': pipe_lr, 'best_params': 'Standard OLS'}

    # 2. Decision Tree Tuning
    pipe_dt = build_pipeline(DecisionTreeRegressor(random_state=42), ['Category'], selected_num_features)
    param_dt = {'model__max_depth': [3, 4, 5, 6], 'model__min_samples_leaf': [1, 2, 4]}
    grid_dt = GridSearchCV(pipe_dt, param_dt, cv=tscv, scoring='neg_mean_absolute_error', n_jobs=-1)
    grid_dt.fit(train_l1[['Category'] + selected_num_features], train_l1['Qty'])
    l1_models['Decision Tree'] = {'pipe': grid_dt.best_estimator_, 'best_params': grid_dt.best_params_}
    print(f"Optimal Hyperparameters (Decision Tree): {grid_dt.best_params_}")

    # 3. Random Forest Tuning
    pipe_rf = build_pipeline(RandomForestRegressor(random_state=42), ['Category'], selected_num_features)
    param_rf = {'model__n_estimators': [50, 100], 'model__max_depth': [4, 6, 8]}
    grid_rf = GridSearchCV(pipe_rf, param_rf, cv=tscv, scoring='neg_mean_absolute_error', n_jobs=-1)
    grid_rf.fit(train_l1[['Category'] + selected_num_features], train_l1['Qty'])
    l1_models['Random Forest'] = {'pipe': grid_rf.best_estimator_, 'best_params': grid_rf.best_params_}
    print(f"Optimal Hyperparameters (Random Forest): {grid_rf.best_params_}")

    # 4. Gradient Boosting Tuning
    pipe_gb = build_pipeline(GradientBoostingRegressor(random_state=42), ['Category'], selected_num_features)
    param_gb = {'model__n_estimators': [50, 100], 'model__max_depth': [3, 4], 'model__learning_rate': [0.03, 0.05]}
    grid_gb = GridSearchCV(pipe_gb, param_gb, cv=tscv, scoring='neg_mean_absolute_error', n_jobs=-1)
    grid_gb.fit(train_l1[['Category'] + selected_num_features], train_l1['Qty'])
    l1_models['Gradient Boosting'] = {'pipe': grid_gb.best_estimator_, 'best_params': grid_gb.best_params_}
    print(f"Optimal Hyperparameters (Gradient Boosting): {grid_gb.best_params_}")

    # -------------------------------------------------------------------------
    # Chart 47: Hyperparameter Tuning Surface & Validation Curves
    # -------------------------------------------------------------------------
    cv_df = pd.DataFrame(grid_gb.cv_results_)
    cv_df['MAE_CV'] = -cv_df['mean_test_score']

    fig, axes = plt.subplots(1, 2, figsize=(13.0, 4.5))
    pivot_cv = cv_df[cv_df['param_model__n_estimators'] == 100].pivot(index='param_model__max_depth', columns='param_model__learning_rate', values='MAE_CV')
    sns.heatmap(pivot_cv, annot=True, fmt='.3f', cmap='YlGnBu_r', ax=axes[0], cbar_kws={'label': 'Cross-Validation MAE'}, linewidths=0.8)
    axes[0].set_xlabel('learning_rate')
    axes[0].set_ylabel('max_depth')
    axes[0].set_title('GridSearchCV Heatmap (n_estimators=100)', fontweight='bold', fontsize=10, color=NAVY)

    for lr, color in zip([0.03, 0.05], [BLUE, GREEN]):
        subset = cv_df[(cv_df['param_model__learning_rate'] == lr) & (cv_df['param_model__max_depth'] == 4)]
        axes[1].plot(subset['param_model__n_estimators'], subset['MAE_CV'], marker='o', linewidth=2.0, color=color, label=f'learning_rate={lr} (depth=4)')

    axes[1].set_xlabel('n_estimators')
    axes[1].set_ylabel('Cross-Validation MAE')
    axes[1].set_xticks([50, 100])
    axes[1].set_title('Validation Curves (max_depth=4)', fontweight='bold', fontsize=10, color=NAVY)
    axes[1].legend(loc='upper right', frameon=True, fontsize=8.5)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '47_hyperparameter_tuning_gridsearch.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Scenario 1 vs Scenario 2 on Validation (Feature Selection Impact)
    # -------------------------------------------------------------------------
    scen_results = []
    for name, m_info in l1_models.items():
        # S1: Full features
        p_full = build_pipeline(
            LinearRegression() if name == 'Linear Regression' else
            DecisionTreeRegressor(max_depth=4, random_state=42) if name == 'Decision Tree' else
            RandomForestRegressor(n_estimators=50, max_depth=6, random_state=42) if name == 'Random Forest' else
            GradientBoostingRegressor(n_estimators=100, max_depth=4, learning_rate=0.05, random_state=42),
            ['Category'], candidate_features
        )
        p_full.fit(train_l1[['Category'] + candidate_features], train_l1['Qty'])
        pred_s1 = p_full.predict(val_l1[['Category'] + candidate_features])
        mae_s1 = mean_absolute_error(val_l1['Qty'], pred_s1)
        rmse_s1 = np.sqrt(mean_squared_error(val_l1['Qty'], pred_s1))
        r2_s1 = r2_score(val_l1['Qty'], pred_s1)
        
        # S2: Selected 5 features
        pred_s2 = m_info['pipe'].predict(val_l1[['Category'] + selected_num_features])
        mae_s2 = mean_absolute_error(val_l1['Qty'], pred_s2)
        rmse_s2 = np.sqrt(mean_squared_error(val_l1['Qty'], pred_s2))
        r2_s2 = r2_score(val_l1['Qty'], pred_s2)
        
        scen_results.append({
            'Algorithm': name,
            'MAE_S1': mae_s1, 'MAE_S2': mae_s2,
            'RMSE_S1': rmse_s1, 'RMSE_S2': rmse_s2,
            'R2_S1': r2_s1, 'R2_S2': r2_s2
        })

    scen_df = pd.DataFrame(scen_results)

    # -------------------------------------------------------------------------
    # Chart 48: Feature Selection Scenario Comparison
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(13.0, 4.5))
    x_scen = np.arange(len(scen_df))
    w_scen = 0.35

    rects_mae1 = axes[0].bar(x_scen - w_scen/2, scen_df['MAE_S1'], w_scen, label='Full 17 Features (S1)', color='#90CDF4')
    rects_mae2 = axes[0].bar(x_scen + w_scen/2, scen_df['MAE_S2'], w_scen, label='Selected 5 Features (S2)', color='#2B6CB0')
    axes[0].set_ylabel('MAE (Qty)')
    axes[0].set_xticks(x_scen)
    axes[0].set_xticklabels(scen_df['Algorithm'], fontweight='bold', fontsize=9)
    axes[0].legend(loc='upper right', frameon=True, fontsize=8.5)
    axes[0].set_ylim(0, max(scen_df['MAE_S1'].max(), scen_df['MAE_S2'].max()) * 1.22)
    set_chart_title(axes[0], "So sánh MAE: Full 17 Biến vs Tuyển chọn 5 Biến Cốt lõi (Validation)")

    for rect in rects_mae1 + rects_mae2:
        h = rect.get_height()
        axes[0].annotate(f'{h:.2f}', xy=(rect.get_x() + rect.get_width()/2, h), xytext=(0, 3),
                         textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=8.5)

    rects_r2_1 = axes[1].bar(x_scen - w_scen/2, scen_df['R2_S1'], w_scen, label='Full 17 Features (S1)', color='#9AE6B4')
    rects_r2_2 = axes[1].bar(x_scen + w_scen/2, scen_df['R2_S2'], w_scen, label='Selected 5 Features (S2)', color='#38A169')
    axes[1].set_ylabel('R² Score')
    axes[1].set_xticks(x_scen)
    axes[1].set_xticklabels(scen_df['Algorithm'], fontweight='bold', fontsize=9)
    axes[1].legend(loc='lower right', frameon=True, fontsize=8.5)
    axes[1].set_ylim(0, 1.0)
    set_chart_title(axes[1], "So sánh R² Score: Full 17 Biến vs Tuyển chọn 5 Biến Cốt lõi (Validation)")

    for rect in rects_r2_1 + rects_r2_2:
        h = rect.get_height()
        axes[1].annotate(f'{h:.3f}', xy=(rect.get_x() + rect.get_width()/2, h), xytext=(0, 3),
                         textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=8.5)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '48_feature_selection_scenario_comparison.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Chart 37 & 38: Validation Model Comparison (MAE, RMSE, R2)
    # -------------------------------------------------------------------------
    algo_df = scen_df[['Algorithm', 'MAE_S2', 'RMSE_S2', 'R2_S2']].rename(columns={'MAE_S2': 'MAE', 'RMSE_S2': 'RMSE', 'R2_S2': 'R2'})
    fig, axes = plt.subplots(1, 2, figsize=(13.0, 4.5))

    rects1 = axes[0].bar(x_scen - w_scen/2, algo_df['MAE'], w_scen, label='MAE', color=BLUE)
    rects2 = axes[0].bar(x_scen + w_scen/2, algo_df['RMSE'], w_scen, label='RMSE', color=CORAL)
    axes[0].set_ylabel('Số lượng (Qty)')
    axes[0].set_xticks(x_scen)
    axes[0].set_xticklabels(algo_df['Algorithm'], fontweight='bold', fontsize=9)
    axes[0].legend(loc='upper right', frameon=True, fontsize=8.5)
    axes[0].set_ylim(0, max(algo_df['RMSE'].max(), algo_df['MAE'].max()) * 1.22)
    set_chart_title(axes[0], "Đánh giá Sai số MAE & RMSE trên Tập Validation")

    for rect in rects1 + rects2:
        h = rect.get_height()
        axes[0].annotate(f'{h:.2f}', xy=(rect.get_x() + rect.get_width()/2, h), xytext=(0, 3),
                         textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=8.5)

    bars = axes[1].bar(algo_df['Algorithm'], algo_df['R2'], color=GREEN, width=0.45, label='R² Score')
    axes[1].set_ylabel('Hệ số Xác định R²')
    axes[1].set_ylim(0, 1.0)
    axes[1].set_xticks(range(len(algo_df)))
    axes[1].set_xticklabels(algo_df['Algorithm'], fontweight='bold', fontsize=9)
    axes[1].axhline(0.70, color=AMBER, linestyle='--', linewidth=1.5, alpha=0.8, label='Target (R²=0.70)')
    axes[1].legend(loc='lower right', frameon=True, fontsize=8.5)
    set_chart_title(axes[1], "Đánh giá Hệ số Giải thích R² trên Tập Validation")

    for bar in bars:
        h = bar.get_height()
        axes[1].annotate(f'{h:.3f}\n({h*100:.1f}%)', xy=(bar.get_x() + bar.get_width()/2, h), xytext=(0, 3),
                         textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=8.5)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '37_algorithm_comparison_mae_rmse_bar.png'), dpi=300)
    plt.savefig(os.path.join(OUTPUT_DIR, '38_algorithm_r2_smape_radar_bar.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Chart 39: Feature Importance (Random Forest vs Gradient Boosting)
    # -------------------------------------------------------------------------
    rf_est = l1_models['Random Forest']['pipe'].named_steps['model']
    gb_est = l1_models['Gradient Boosting']['pipe'].named_steps['model']
    feat_names = l1_models['Random Forest']['pipe'].named_steps['prep'].get_feature_names_out()

    num_imp_rf = []
    num_imp_gb = []
    for f in selected_num_features:
        idx = list(feat_names).index(f'num__{f}')
        num_imp_rf.append(rf_est.feature_importances_[idx])
        num_imp_gb.append(gb_est.feature_importances_[idx])

    feat_imp_df = pd.DataFrame({
        'Feature': selected_num_features,
        'Random Forest': np.array(num_imp_rf) * 100 / sum(num_imp_rf),
        'Gradient Boosting': np.array(num_imp_gb) * 100 / sum(num_imp_gb)
    }).sort_values('Gradient Boosting', ascending=True)

    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    y_f = np.arange(len(feat_imp_df))
    h_f = 0.35

    ax.barh(y_f - h_f/2, feat_imp_df['Random Forest'], height=h_f, label='Random Forest', color=BLUE)
    ax.barh(y_f + h_f/2, feat_imp_df['Gradient Boosting'], height=h_f, label='Gradient Boosting', color=GREEN)
    set_chart_title(ax, "So sánh Tầm quan trọng Đặc trưng (%) giữa Random Forest và Gradient Boosting")
    ax.set_yticks(y_f)
    ax.set_yticklabels(feat_imp_df['Feature'], fontweight='bold', fontsize=9)
    ax.set_xlabel('Tỷ lệ Đóng góp (%)', fontsize=9.5)
    ax.legend(loc='lower right', frameon=True)

    for i, (_, row) in enumerate(feat_imp_df.iterrows()):
        ax.annotate(f"{row['Random Forest']:.1f}%", xy=(row['Random Forest'], i - h_f/2), xytext=(3, 0), textcoords="offset points", va='center', fontsize=7.5)
        ax.annotate(f"{row['Gradient Boosting']:.1f}%", xy=(row['Gradient Boosting'], i + h_f/2), xytext=(3, 0), textcoords="offset points", va='center', fontsize=7.5)

    ax.set_xlim(0, max(feat_imp_df[['Random Forest', 'Gradient Boosting']].max()) * 1.18)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '39_algorithm_feature_importance_bar.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # 2. LEVEL 2 TUNING & EVALUATION (ALL 4 ALGORITHMS)
    # -------------------------------------------------------------------------
    l2_models = {}
    pipe_l2_lr = build_pipeline(LinearRegression(), ['Category', 'Item Name'], selected_num_features)
    pipe_l2_lr.fit(train_l2[['Category', 'Item Name'] + selected_num_features], train_l2['Qty'])
    l2_models['Linear Regression'] = {'pipe': pipe_l2_lr, 'best_params': 'Standard OLS'}

    pipe_l2_dt = build_pipeline(DecisionTreeRegressor(random_state=42), ['Category', 'Item Name'], selected_num_features)
    param_l2_dt = {'model__max_depth': [4, 6], 'model__min_samples_leaf': [2, 5]}
    grid_l2_dt = GridSearchCV(pipe_l2_dt, param_l2_dt, cv=tscv, scoring='neg_mean_absolute_error', n_jobs=-1)
    grid_l2_dt.fit(train_l2[['Category', 'Item Name'] + selected_num_features], train_l2['Qty'])
    l2_models['Decision Tree'] = {'pipe': grid_l2_dt.best_estimator_, 'best_params': grid_l2_dt.best_params_}

    pipe_l2_rf = build_pipeline(RandomForestRegressor(n_estimators=50, max_depth=6, random_state=42), ['Category', 'Item Name'], selected_num_features)
    pipe_l2_rf.fit(train_l2[['Category', 'Item Name'] + selected_num_features], train_l2['Qty'])
    l2_models['Random Forest'] = {'pipe': pipe_l2_rf, 'best_params': "{'max_depth': 6, 'n_estimators': 50}"}

    pipe_l2_gb = build_pipeline(GradientBoostingRegressor(n_estimators=50, max_depth=4, learning_rate=0.05, random_state=42), ['Category', 'Item Name'], selected_num_features)
    pipe_l2_gb.fit(train_l2[['Category', 'Item Name'] + selected_num_features], train_l2['Qty'])
    l2_models['Gradient Boosting'] = {'pipe': pipe_l2_gb, 'best_params': "{'max_depth': 4, 'n_estimators': 50, 'learning_rate': 0.05}"}

    # Evaluate all 4 algorithms on Validation set
    val_results_l2 = []
    for name, m_info in l2_models.items():
        p = m_info['pipe'].predict(val_l2[['Category', 'Item Name'] + selected_num_features])
        val_l2_c = val_l2.copy()
        val_l2_c['Pred_Item'] = p
        bu_val = val_l2_c.groupby(['Date', 'Category'])['Pred_Item'].sum().reset_index()
        val_l1_m = pd.merge(val_l1[['Date', 'Category', 'Qty']], bu_val, on=['Date', 'Category'], how='inner')
        val_results_l2.append({
            'Algorithm': name,
            'Item_Val_MAE': mean_absolute_error(val_l2['Qty'], p),
            'Item_Val_RMSE': np.sqrt(mean_squared_error(val_l2['Qty'], p)),
            'Item_Val_R2': r2_score(val_l2['Qty'], p),
            'BU_Category_Val_MAE': mean_absolute_error(val_l1_m['Qty'], val_l1_m['Pred_Item']),
            'BU_Category_Val_RMSE': np.sqrt(mean_squared_error(val_l1_m['Qty'], val_l1_m['Pred_Item'])),
            'BU_Category_Val_R2': r2_score(val_l1_m['Qty'], val_l1_m['Pred_Item'])
        })
    df_val_l2 = pd.DataFrame(val_results_l2)
    print("\n=== LEVEL 2 VALIDATION MODEL RANKING (ALL 4 ALGORITHMS) ===")
    print(df_val_l2.sort_values('Item_Val_RMSE').to_string(index=False))

    # -------------------------------------------------------------------------
    # Chart 37b / Chart 52: Level 2 Validation Comparison (Item Level)
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(13.0, 4.5))
    x_l2 = np.arange(len(df_val_l2))
    w_l2 = 0.35

    rects_l2_1 = axes[0].bar(x_l2 - w_l2/2, df_val_l2['Item_Val_MAE'], w_l2, label='MAE (Item)', color=BLUE)
    rects_l2_2 = axes[0].bar(x_l2 + w_l2/2, df_val_l2['Item_Val_RMSE'], w_l2, label='RMSE (Item)', color=CORAL)
    axes[0].set_ylabel('Số lượng Món ăn (Item Qty)', fontsize=9.5, fontweight='bold', color=NAVY)
    axes[0].set_xticks(x_l2)
    axes[0].set_xticklabels(df_val_l2['Algorithm'], fontweight='bold', fontsize=9)
    axes[0].legend(loc='upper right', frameon=True, fontsize=8.5)
    axes[0].set_ylim(0, max(df_val_l2['Item_Val_RMSE'].max(), df_val_l2['Item_Val_MAE'].max()) * 1.25)
    set_chart_title(axes[0], "Đánh giá Sai số MAE & RMSE Cấp độ 2 (Item Level) trên Validation")

    for rect in rects_l2_1 + rects_l2_2:
        h = rect.get_height()
        axes[0].annotate(f'{h:.2f}', xy=(rect.get_x() + rect.get_width()/2, h), xytext=(0, 3),
                         textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=8.5)

    bars_l2 = axes[1].bar(df_val_l2['Algorithm'], df_val_l2['Item_Val_R2'], color=GREEN, width=0.45, label='R² Score (Item)')
    axes[1].set_ylabel('Hệ số Xác định R²', fontsize=9.5, fontweight='bold', color=NAVY)
    axes[1].set_ylim(0, 1.0)
    axes[1].set_xticks(range(len(df_val_l2)))
    axes[1].set_xticklabels(df_val_l2['Algorithm'], fontweight='bold', fontsize=9)
    axes[1].axhline(0.60, color=AMBER, linestyle='--', linewidth=1.5, alpha=0.8, label='Target Benchmark (R²=0.60)')
    axes[1].legend(loc='lower right', frameon=True, fontsize=8.5)
    set_chart_title(axes[1], "Đánh giá Hệ số Giải thích R² Cấp độ 2 (Item Level) trên Validation")

    for bar in bars_l2:
        h = bar.get_height()
        axes[1].annotate(f'{h:.3f}\n({h*100:.1f}%)', xy=(bar.get_x() + bar.get_width()/2, h), xytext=(0, 3),
                         textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=8.5)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '37b_level2_algorithm_comparison_mae_rmse_bar.png'), dpi=300)
    plt.savefig(os.path.join(OUTPUT_DIR, '52_level2_algorithm_comparison_bar.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Chart 53: Bottom-Up Aggregation Comparison across Algorithms (Validation)
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(13.0, 4.5))

    rects_bu_1 = axes[0].bar(x_l2 - w_l2/2, df_val_l2['BU_Category_Val_MAE'], w_l2, label='Bottom-Up MAE', color='#805AD5')
    rects_bu_2 = axes[0].bar(x_l2 + w_l2/2, df_val_l2['BU_Category_Val_RMSE'], w_l2, label='Bottom-Up RMSE', color=AMBER)
    axes[0].set_ylabel('Số lượng Danh mục (Category Qty)', fontsize=9.5, fontweight='bold', color=NAVY)
    axes[0].set_xticks(x_l2)
    axes[0].set_xticklabels(df_val_l2['Algorithm'], fontweight='bold', fontsize=9)
    axes[0].legend(loc='upper right', frameon=True, fontsize=8.5)
    axes[0].set_ylim(0, max(df_val_l2['BU_Category_Val_RMSE'].max(), df_val_l2['BU_Category_Val_MAE'].max()) * 1.25)
    set_chart_title(axes[0], "Hiệu năng Bottom-Up khi Cộng gộp từ Cấp độ 2 lên Cấp độ 1 (Validation)")

    for rect in rects_bu_1 + rects_bu_2:
        h = rect.get_height()
        axes[0].annotate(f'{h:.2f}', xy=(rect.get_x() + rect.get_width()/2, h), xytext=(0, 3),
                         textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=8.5)

    bars_bu = axes[1].bar(df_val_l2['Algorithm'], df_val_l2['BU_Category_Val_R2'], color=TEAL, width=0.45, label='Bottom-Up R²')
    axes[1].set_ylabel('Hệ số Xác định R²', fontsize=9.5, fontweight='bold', color=NAVY)
    axes[1].set_ylim(0, 1.0)
    axes[1].set_xticks(range(len(df_val_l2)))
    axes[1].set_xticklabels(df_val_l2['Algorithm'], fontweight='bold', fontsize=9)
    axes[1].axhline(0.70, color=CORAL, linestyle='--', linewidth=1.5, alpha=0.8, label='Level 1 Target (R²=0.70)')
    axes[1].legend(loc='lower right', frameon=True, fontsize=8.5)
    set_chart_title(axes[1], "Hệ số Giải thích R² Bottom-Up khi Cộng gộp lên Cấp độ 1 (Validation)")

    for bar in bars_bu:
        h = bar.get_height()
        axes[1].annotate(f'{h:.3f}\n({h*100:.1f}%)', xy=(bar.get_x() + bar.get_width()/2, h), xytext=(0, 3),
                         textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=8.5)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '53_level2_bottomup_algorithm_comparison_bar.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # 3. FINAL RETRAINING ON TRAIN + VALIDATION & TEST EVALUATION
    # -------------------------------------------------------------------------
    # Level 1 Direct (Linear Regression - Best Model from Validation)
    best_l1_model = build_pipeline(LinearRegression(), ['Category'], selected_num_features)
    best_l1_model.fit(train_val_l1[['Category'] + selected_num_features], train_val_l1['Qty'])
    test_l1['Pred_Aggregate'] = best_l1_model.predict(test_l1[['Category'] + selected_num_features])

    # Fit Decision Tree for visual comparison overlay
    best_l1_dt = build_pipeline(DecisionTreeRegressor(max_depth=4, min_samples_leaf=4, random_state=42), ['Category'], selected_num_features)
    best_l1_dt.fit(train_val_l1[['Category'] + selected_num_features], train_val_l1['Qty'])
    test_l1['Pred_DT'] = best_l1_dt.predict(test_l1[['Category'] + selected_num_features])

    # Level 2 Direct (Linear Regression - Best Model from Validation)
    best_l2_model = build_pipeline(LinearRegression(), ['Category', 'Item Name'], selected_num_features)
    best_l2_model.fit(train_val_l2[['Category', 'Item Name'] + selected_num_features], train_val_l2['Qty'])
    test_l2['Pred_Item'] = best_l2_model.predict(test_l2[['Category', 'Item Name'] + selected_num_features])

    # Level 1 Bottom-Up (Sum of Level 2 predictions up to Category Level)
    bottom_up_agg = test_l2.groupby(['Date', 'Category'])['Pred_Item'].sum().reset_index()
    bottom_up_agg.rename(columns={'Pred_Item': 'Pred_BottomUp'}, inplace=True)

    eval_df = pd.merge(test_l1[['Date', 'Category', 'Qty', 'Pred_Aggregate', 'Pred_DT']], bottom_up_agg, on=['Date', 'Category'], how='inner')
    eval_df['Err_Aggregate'] = np.abs(eval_df['Qty'] - eval_df['Pred_Aggregate'])
    eval_df['Err_BottomUp'] = np.abs(eval_df['Qty'] - eval_df['Pred_BottomUp'])
    eval_df['Residuals_Aggregate'] = eval_df['Qty'] - eval_df['Pred_Aggregate']

    mae_agg = mean_absolute_error(eval_df['Qty'], eval_df['Pred_Aggregate'])
    rmse_agg = np.sqrt(mean_squared_error(eval_df['Qty'], eval_df['Pred_Aggregate']))
    r2_agg = r2_score(eval_df['Qty'], eval_df['Pred_Aggregate'])

    mae_bu = mean_absolute_error(eval_df['Qty'], eval_df['Pred_BottomUp'])
    rmse_bu = np.sqrt(mean_squared_error(eval_df['Qty'], eval_df['Pred_BottomUp']))
    r2_bu = r2_score(eval_df['Qty'], eval_df['Pred_BottomUp'])

    mae_item = mean_absolute_error(test_l2['Qty'], test_l2['Pred_Item'])
    rmse_item = np.sqrt(mean_squared_error(test_l2['Qty'], test_l2['Pred_Item']))
    r2_item = r2_score(test_l2['Qty'], test_l2['Pred_Item'])

    # Level 1 Validation Model Ranking Table
    print("\n=== LEVEL 1 VALIDATION MODEL RANKING ===")
    val_results_l1 = []
    for name, m_info in l1_models.items():
        p = m_info['pipe'].predict(val_l1[['Category'] + selected_num_features])
        val_results_l1.append({
            'Model': name,
            'Best_Params': str(m_info['best_params']),
            'Val_MAE': mean_absolute_error(val_l1['Qty'], p),
            'Val_RMSE': np.sqrt(mean_squared_error(val_l1['Qty'], p)),
            'Val_R2': r2_score(val_l1['Qty'], p)
        })
    print(pd.DataFrame(val_results_l1).sort_values('Val_RMSE').to_string(index=False))

    # Level 2 Retraining and Evaluation on Test Set for all 4 algorithms
    test_results_l2 = []
    for name in l2_models.keys():
        model_obj = (
            LinearRegression() if name == 'Linear Regression' else
            DecisionTreeRegressor(max_depth=6, min_samples_leaf=5, random_state=42) if name == 'Decision Tree' else
            RandomForestRegressor(n_estimators=50, max_depth=6, random_state=42) if name == 'Random Forest' else
            GradientBoostingRegressor(n_estimators=50, max_depth=4, learning_rate=0.05, random_state=42)
        )
        p_retrain = build_pipeline(model_obj, ['Category', 'Item Name'], selected_num_features)
        p_retrain.fit(train_val_l2[['Category', 'Item Name'] + selected_num_features], train_val_l2['Qty'])
        pred_test = p_retrain.predict(test_l2[['Category', 'Item Name'] + selected_num_features])
        
        test_l2_c = test_l2.copy()
        test_l2_c['Pred_Item'] = pred_test
        bu_test = test_l2_c.groupby(['Date', 'Category'])['Pred_Item'].sum().reset_index()
        test_l1_m = pd.merge(test_l1[['Date', 'Category', 'Qty']], bu_test, on=['Date', 'Category'], how='inner')
        
        test_results_l2.append({
            'Algorithm': name,
            'Item_Test_MAE': mean_absolute_error(test_l2['Qty'], pred_test),
            'Item_Test_RMSE': np.sqrt(mean_squared_error(test_l2['Qty'], pred_test)),
            'Item_Test_R2': r2_score(test_l2['Qty'], pred_test),
            'BU_Cat_Test_MAE': mean_absolute_error(test_l1_m['Qty'], test_l1_m['Pred_Item']),
            'BU_Cat_Test_RMSE': np.sqrt(mean_squared_error(test_l1_m['Qty'], test_l1_m['Pred_Item'])),
            'BU_Cat_Test_R2': r2_score(test_l1_m['Qty'], test_l1_m['Pred_Item'])
        })
    print("\n=== LEVEL 2 TEST MODEL RANKING (ALL 4 ALGORITHMS) ===")
    print(pd.DataFrame(test_results_l2).sort_values('Item_Test_RMSE').to_string(index=False))

    final_test_table = [
        {'Level': 'Level 1', 'Strategy': 'Direct', 'Model': 'Linear Regression', 'Evaluation Granularity': 'Category (Qty)', 'MAE': mae_agg, 'RMSE': rmse_agg, 'R2': r2_agg},
        {'Level': 'Level 1', 'Strategy': 'Bottom-Up', 'Model': 'Sum of Item LR', 'Evaluation Granularity': 'Category (Qty)', 'MAE': mae_bu, 'RMSE': rmse_bu, 'R2': r2_bu},
        {'Level': 'Level 2', 'Strategy': 'Direct', 'Model': 'Linear Regression', 'Evaluation Granularity': 'Item (Qty)', 'MAE': mae_item, 'RMSE': rmse_item, 'R2': r2_item},
        {'Level': 'Level 2', 'Strategy': 'Bottom-Up', 'Model': 'N/A', 'Evaluation Granularity': 'N/A (Lowest Granularity)', 'MAE': np.nan, 'RMSE': np.nan, 'R2': np.nan}
    ]
    print("\n=== FINAL TEST RESULTS TABLE (RETRAINED ON TRAIN + VAL) ===")
    print(pd.DataFrame(final_test_table).to_string(index=False))

    # -------------------------------------------------------------------------
    # Chart 40: Multi-Algorithm Prediction Subplots (Actual vs LR vs DT on Test)
    # -------------------------------------------------------------------------
    test_daily_comp = eval_df.groupby('Date').agg({
        'Qty': 'sum',
        'Pred_Aggregate': 'sum',
        'Pred_DT': 'sum'
    }).reset_index()

    fig, axes = plt.subplots(2, 1, figsize=(11.5, 6.0), sharex=True)
    axes[0].plot(test_daily_comp['Date'], test_daily_comp['Qty'], color='black', label='Nhu cầu Thực tế', linewidth=2.0)
    axes[0].plot(test_daily_comp['Date'], test_daily_comp['Pred_Aggregate'], color=BLUE, label='Dự báo Linear Regression', linewidth=1.6, linestyle='--')
    axes[0].set_ylabel('Sản lượng (Qty)')
    axes[0].set_title('Mô hình Linear Regression (Tối ưu nhất) vs Thực tế trên Tập Test', fontweight='bold', fontsize=10, color=NAVY)
    axes[0].legend(loc='upper right', frameon=True, fontsize=9)

    axes[1].plot(test_daily_comp['Date'], test_daily_comp['Qty'], color='black', label='Nhu cầu Thực tế', linewidth=2.0)
    axes[1].plot(test_daily_comp['Date'], test_daily_comp['Pred_DT'], color=CORAL, label='Dự báo Decision Tree', linewidth=1.6, linestyle='-.')
    axes[1].set_ylabel('Sản lượng (Qty)')
    axes[1].set_xlabel('Ngày')
    axes[1].set_title('Mô hình Decision Tree (Cơ sở đơn lẻ) vs Thực tế trên Tập Test', fontweight='bold', fontsize=10, color=NAVY)
    axes[1].legend(loc='upper right', frameon=True, fontsize=9)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '40_algorithm_prediction_lines_overlay.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Chart 17: Time Series Line Chart (Actual vs Direct Aggregate vs Bottom-Up)
    # -------------------------------------------------------------------------
    daily_eval = eval_df.groupby('Date')[['Qty', 'Pred_Aggregate', 'Pred_BottomUp']].sum().reset_index()
    fig, ax = plt.subplots(figsize=(11.5, 4.5))
    ax.plot(daily_eval['Date'], daily_eval['Qty'], color='black', label='Thực tế (Actual Demand)', linewidth=2.0)
    ax.plot(daily_eval['Date'], daily_eval['Pred_Aggregate'], color=BLUE, label=f'Level 1 Direct (MAE={mae_agg:.2f}, R²={r2_agg:.3f})', linewidth=1.6, linestyle='--')
    ax.plot(daily_eval['Date'], daily_eval['Pred_BottomUp'], color=CORAL, label=f'Level 1 Bottom-Up (MAE={mae_bu:.2f}, R²={r2_bu:.3f})', linewidth=1.6, linestyle=':')
    set_chart_title(ax, "So sánh Chuỗi Thời gian Dự báo trên Tập Test: Level 1 Direct vs Level 1 Bottom-Up")
    ax.set_xlabel('Ngày')
    ax.set_ylabel('Sản lượng (Qty)')
    ax.legend(loc='upper right')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '17_actual_vs_predicted_lines.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Chart 18: Diagonal y = x Plot
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.5))
    max_val = max(eval_df['Qty'].max(), eval_df['Pred_Aggregate'].max(), eval_df['Pred_BottomUp'].max()) * 1.05

    axes[0].scatter(eval_df['Qty'], eval_df['Pred_Aggregate'], alpha=0.6, color=BLUE, s=25)
    axes[0].plot([0, max_val], [0, max_val], 'r--', label='Đường chuẩn y = x')
    axes[0].set_title(f'Level 1 Direct (MAE: {mae_agg:.2f}, R²: {r2_agg:.3f})', fontweight='bold', fontsize=10, color=NAVY)
    axes[0].set_xlabel('Thực tế (Actual Qty)')
    axes[0].set_ylabel('Dự báo (Predicted Qty)')
    axes[0].legend()

    axes[1].scatter(eval_df['Qty'], eval_df['Pred_BottomUp'], alpha=0.6, color=CORAL, s=25)
    axes[1].plot([0, max_val], [0, max_val], 'r--', label='Đường chuẩn y = x')
    axes[1].set_title(f'Level 1 Bottom-Up (MAE: {mae_bu:.2f}, R²: {r2_bu:.3f})', fontweight='bold', fontsize=10, color=NAVY)
    axes[1].set_xlabel('Thực tế (Actual Qty)')
    axes[1].set_ylabel('Dự báo (Predicted Qty)')
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '18_actual_vs_predicted_scatter_diagonal.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Chart 19: Absolute Error Boxplot + Stripplot
    # -------------------------------------------------------------------------
    err_data = pd.DataFrame({
        'Phương pháp': ['Level 1 Direct'] * len(eval_df) + ['Level 1 Bottom-Up'] * len(eval_df),
        'Absolute Error': pd.concat([eval_df['Err_Aggregate'], eval_df['Err_BottomUp']], ignore_index=True)
    })

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    sns.boxplot(data=err_data, x='Phương pháp', y='Absolute Error', hue='Phương pháp', palette=[BLUE, CORAL], ax=ax, width=0.35, boxprops=dict(alpha=0.7), legend=False)
    sns.stripplot(data=err_data, x='Phương pháp', y='Absolute Error', color=GRAY_DARK, alpha=0.25, jitter=0.15, size=3.5, ax=ax)
    set_chart_title(ax, "Phân phối Sai số Tuyệt đối (|Actual - Predicted|) trên Tập Test")
    ax.set_ylabel('Absolute Error (Qty)')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '19_absolute_error_boxplot.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Chart 20: Level & Strategy Comparison on Test
    # -------------------------------------------------------------------------
    strat_df = pd.DataFrame({
        'Strategy': ['Direct Aggregate\n(Cấp 1)', 'Bottom-Up\n(Cấp 2 → 1)'],
        'MAE': [mae_agg, mae_bu],
        'RMSE': [rmse_agg, rmse_bu],
        'R2': [r2_agg, r2_bu]
    })

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.8), gridspec_kw={'width_ratios': [1.3, 1.0]})

    x_s = np.arange(len(strat_df))
    w_s = 0.32

    rects1 = axes[0].bar(x_s - w_s/2, strat_df['MAE'], w_s, label='MAE (Qty)', color=BLUE, zorder=3)
    rects2 = axes[0].bar(x_s + w_s/2, strat_df['RMSE'], w_s, label='RMSE (Qty)', color=CORAL, zorder=3)

    axes[0].set_ylabel('Số lượng sản phẩm (Qty)', fontsize=9.5, fontweight='bold', color=NAVY)
    axes[0].set_xticks(x_s)
    axes[0].set_xticklabels(strat_df['Strategy'], fontweight='bold', fontsize=9.5, color=NAVY)
    axes[0].set_ylim(0, max(strat_df['RMSE']) * 1.22)
    apply_academic_style(axes[0], title='Đánh giá Sai số MAE & RMSE trên Tập Test (Cùng Granularity)', grid='y')
    axes[0].legend(loc='upper right', frameon=True, fontsize=9)

    for rect in rects1 + rects2:
        h = rect.get_height()
        axes[0].annotate(f'{h:.2f}', xy=(rect.get_x() + rect.get_width()/2, h), xytext=(0, 3),
                         textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=9.2)

    bars = axes[1].bar(strat_df['Strategy'], strat_df['R2'], color=GREEN, width=0.42, label='R² Score', zorder=3)
    axes[1].set_ylabel('Hệ số Xác định R²', fontsize=9.5, fontweight='bold', color=NAVY)
    axes[1].set_ylim(0, 1.0)
    axes[1].set_xticks(range(len(strat_df)))
    axes[1].set_xticklabels(strat_df['Strategy'], fontweight='bold', fontsize=9.5, color=NAVY)
    axes[1].axhline(0.70, color=AMBER, linestyle='--', linewidth=1.5, alpha=0.9, label='Target (R² = 0.70)', zorder=2)
    apply_academic_style(axes[1], title='Đánh giá Hệ số Giải thích R² trên Tập Test', grid='y')
    axes[1].legend(loc='lower right', frameon=True, fontsize=9)

    for bar in bars:
        h = bar.get_height()
        axes[1].annotate(f'{h:.3f}\n({h*100:.1f}%)', xy=(bar.get_x() + bar.get_width()/2, h), xytext=(0, 3),
                         textcoords="offset points", ha='center', va='bottom', fontweight='bold', fontsize=9.2)

    plt.suptitle('So sánh Chỉ số Hiệu năng trên cùng Đơn vị Category Qty (Tập Test: 04/12/2023 → 30/12/2023)',
                 fontsize=12, fontweight='bold', color=NAVY, y=0.99)
    plt.tight_layout()
    plt.subplots_adjust(top=0.88, wspace=0.28)
    plt.savefig(os.path.join(OUTPUT_DIR, '20_metrics_comparison_bar.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Chart 50: Direct vs Bottom-Up Dumbbell Chart by Category (Test Set)
    # -------------------------------------------------------------------------
    cat_mae_list = []
    for cat, grp in eval_df.groupby('Category'):
        mae_dir = mean_absolute_error(grp['Qty'], grp['Pred_Aggregate'])
        mae_bu = mean_absolute_error(grp['Qty'], grp['Pred_BottomUp'])
        winner = 'Direct' if mae_dir <= mae_bu else 'Bottom-Up'
        diff = abs(mae_dir - mae_bu)
        cat_mae_list.append({
            'Category': cat,
            'MAE_Direct': round(mae_dir, 2),
            'MAE_BottomUp': round(mae_bu, 2),
            'Better_Strategy': winner,
            'MAE_Difference': round(diff, 2),
            'Max_MAE': max(mae_dir, mae_bu)
        })

    cat_mae_df = pd.DataFrame(cat_mae_list)
    print("\n=== DIRECT VS BOTTOM-UP MAE BY CATEGORY (TEST SET) ===")
    print(cat_mae_df[['Category', 'MAE_Direct', 'MAE_BottomUp', 'Better_Strategy', 'MAE_Difference']].to_string(index=False))
    dir_wins_cnt = (cat_mae_df['Better_Strategy'] == 'Direct').sum()
    bu_wins_cnt = (cat_mae_df['Better_Strategy'] == 'Bottom-Up').sum()
    tot_cats = len(cat_mae_df)
    print(f"\nDirect wins: {dir_wins_cnt} / {tot_cats} categories")
    print(f"Bottom-Up wins: {bu_wins_cnt} / {tot_cats} categories\n")

    comp_plot_df = cat_mae_df.sort_values('Max_MAE', ascending=True).reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(10.0, 5.2))
    y_pos = np.arange(len(comp_plot_df))

    for i, row in comp_plot_df.iterrows():
        ax.plot([row['MAE_Direct'], row['MAE_BottomUp']], [i, i], color='#CBD5E0', linewidth=2.5, zorder=2)

    dir_pts = comp_plot_df['MAE_Direct'].copy()
    bu_pts = comp_plot_df['MAE_BottomUp'].copy()
    for i in range(len(comp_plot_df)):
        if abs(dir_pts[i] - bu_pts[i]) < 0.06:
            if dir_pts[i] <= bu_pts[i]:
                dir_pts[i] -= 0.05
                bu_pts[i] += 0.05
            else:
                bu_pts[i] -= 0.05
                dir_pts[i] += 0.05

    ax.scatter(dir_pts, y_pos, color=BLUE, s=105, zorder=4, label='Direct Aggregate (Cấp 1)', edgecolor='white', linewidth=1.5)
    ax.scatter(bu_pts, y_pos, color=CORAL, s=105, zorder=4, label='Bottom-Up (Cấp 2 → 1)', edgecolor='white', linewidth=1.5)

    for i, row in comp_plot_df.iterrows():
        d_val = row['MAE_Direct']
        b_val = row['MAE_BottomUp']
        if dir_pts[i] <= bu_pts[i]:
            ax.annotate(f'{d_val:.2f}', xy=(dir_pts[i], i), xytext=(-9, 0), textcoords='offset points',
                        ha='right', va='center', fontsize=9, fontweight='bold', color=BLUE)
            ax.annotate(f'{b_val:.2f}', xy=(bu_pts[i], i), xytext=(9, 0), textcoords='offset points',
                        ha='left', va='center', fontsize=9, fontweight='bold', color=CORAL)
        else:
            ax.annotate(f'{b_val:.2f}', xy=(bu_pts[i], i), xytext=(-9, 0), textcoords='offset points',
                        ha='right', va='center', fontsize=9, fontweight='bold', color=CORAL)
            ax.annotate(f'{d_val:.2f}', xy=(dir_pts[i], i), xytext=(9, 0), textcoords='offset points',
                        ha='left', va='center', fontsize=9, fontweight='bold', color=BLUE)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(comp_plot_df['Category'], fontsize=10, fontweight='bold', color=NAVY)
    ax.set_xlabel('MAE (Số lượng sản phẩm - Qty)', fontsize=9.8, fontweight='bold', color=NAVY, labelpad=8)
    ax.set_xlim(-0.8, comp_plot_df['Max_MAE'].max() + 1.2)
    ax.grid(axis='x', linestyle='--', alpha=0.5, color='#E2E8F0', zorder=0)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#CBD5E0')
    ax.spines['bottom'].set_color('#CBD5E0')
    ax.legend(loc='lower right', frameon=True, facecolor='white', edgecolor='#E2E8F0', fontsize=9.5)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '50_direct_vs_bottomup_by_category_dumbbell.png'), dpi=300)
    plt.savefig(os.path.join(OUTPUT_DIR, 'chart_direct_vs_bottomup_by_category.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Chart 21: Error Heatmap Category x Day of Week (MAE)
    # -------------------------------------------------------------------------
    eval_df['Day_of_Week'] = eval_df['Date'].dt.day_name()
    eval_df['Day_of_Week'] = pd.Categorical(eval_df['Day_of_Week'], categories=dow_order, ordered=True)
    error_pivot = eval_df.pivot_table(index='Category', columns='Day_of_Week', values='Err_BottomUp', aggfunc='mean', observed=False)

    fig, ax = plt.subplots(figsize=(9, 4.8))
    sns.heatmap(error_pivot, annot=True, fmt='.2f', cmap='OrRd', ax=ax, cbar_kws={'label': 'MAE'}, linewidths=0.5)
    set_chart_title(ax, "Phân bổ Sai số Dự báo MAE theo Danh mục và Ngày trong tuần (Tập Test)")
    ax.set_xlabel('Ngày trong tuần')
    ax.set_ylabel('Danh mục')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '21_error_category_dow_heatmap.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Chart 51: Error Heatmap Category x Day of Week (WAPE Metric)
    # -------------------------------------------------------------------------
    wape_grp = eval_df.groupby(['Category', 'Day_of_Week'], observed=False).agg({
        'Err_BottomUp': 'sum',
        'Qty': 'sum'
    }).reset_index()

    wape_grp['WAPE'] = np.where(
        wape_grp['Qty'] > 0,
        (wape_grp['Err_BottomUp'] / wape_grp['Qty']) * 100,
        np.nan
    )

    wape_pivot = wape_grp.pivot(index='Category', columns='Day_of_Week', values='WAPE')

    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    cmap_wape = plt.cm.OrRd.copy()
    cmap_wape.set_bad('#EDF2F7')

    annot_wape = wape_pivot.copy().astype(object)
    for r in wape_pivot.index:
        for c in wape_pivot.columns:
            val = wape_pivot.loc[r, c]
            annot_wape.loc[r, c] = f'{val:.1f}%' if pd.notnull(val) else ''

    sns.heatmap(wape_pivot, annot=annot_wape.values, fmt='', cmap=cmap_wape, ax=ax,
                cbar_kws={'label': 'WAPE (%)'}, linewidths=0.5, vmin=0, vmax=200)

    for r_idx, r in enumerate(wape_pivot.index):
        for c_idx, c in enumerate(wape_pivot.columns):
            if pd.isna(wape_pivot.loc[r, c]):
                ax.text(c_idx + 0.5, r_idx + 0.5, '—', ha='center', va='center', color='#718096', fontsize=12, fontweight='bold')

    set_chart_title(ax, "Phân bổ Sai số Dự báo Tương đối WAPE (%) theo Danh mục và Ngày trong tuần (Tập Test)")
    ax.set_xlabel('Ngày trong tuần')
    ax.set_ylabel('Danh mục')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '51_wape_category_dow_heatmap.png'), dpi=300)
    plt.savefig(os.path.join(OUTPUT_DIR, 'chart_wape_category_dow_heatmap.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Chart 31: Residuals vs Fitted Plot
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.scatter(eval_df['Pred_Aggregate'], eval_df['Residuals_Aggregate'], alpha=0.55, color=BLUE, edgecolors='none', s=30)
    ax.axhline(0, color=CORAL, linestyle='--', linewidth=1.6, label='Đường chuẩn = 0')
    set_chart_title(ax, "Đồ thị Phần dư theo Giá trị Dự báo (Residuals vs. Fitted Plot)")
    ax.set_xlabel('Giá trị Dự báo (Fitted Values)')
    ax.set_ylabel('Phần dư (Residuals)')
    ax.legend(loc='upper right')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '31_residuals_vs_fitted_scatter.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Chart 32: Histogram of Residuals with KDE Curve
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.histplot(eval_df['Residuals_Aggregate'], kde=True, ax=ax, color=TEAL, bins=25, stat='density')
    res_mean = eval_df['Residuals_Aggregate'].mean()
    ax.axvline(0, color=CORAL, linestyle='--', linewidth=1.6, label=f'Đỉnh 0 (Mean = {res_mean:.2f})')
    set_chart_title(ax, "Biểu đồ Tần số Phần dư (Histogram of Residuals với KDE Curve)")
    ax.set_xlabel('Phần dư (Residuals)')
    ax.set_ylabel('Mật độ (Density)')
    ax.legend(loc='upper right')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '32_residuals_histogram_distribution.png'), dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Chart 33: Normal P-P Plot (Probability Plot)
    # -------------------------------------------------------------------------
    res_vals = eval_df['Residuals_Aggregate'].values
    z = (res_vals - np.mean(res_vals)) / np.std(res_vals)
    z_sorted = np.sort(z)
    p_data = stats.norm.cdf(z_sorted)
    p_theory = (np.arange(1, len(z) + 1) - 0.5) / len(z)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.scatter(p_theory, p_data, color=PURPLE, alpha=0.6, s=25)
    ax.plot([0, 1], [0, 1], color=CORAL, linestyle='--', linewidth=1.6, label='Đường chuẩn 45°')
    set_chart_title(ax, "Biểu đồ Xác suất Chuẩn Phần dư (Normal P-P Plot)")
    ax.set_xlabel('Xác suất Lý thuyết')
    ax.set_ylabel('Xác suất Thực tế Quan sát')
    ax.legend(loc='upper left')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, '33_residuals_normal_pp_plot.png'), dpi=300)
    plt.close()

    print("Phase 3 Predictive modeling and diagnostics completed successfully!")

    return {
        'eval_df': eval_df,
        'test_l1': test_l1,
        'test_l2': test_l2,
        'val_l1': val_l1,
        'val_l2': val_l2,
        'l1_models': l1_models,
        'l2_models': l2_models,
        'cat_mae_df': cat_mae_df,
        'mae_agg': mae_agg,
        'rmse_agg': rmse_agg,
        'r2_agg': r2_agg,
        'mae_bu': mae_bu,
        'rmse_bu': rmse_bu,
        'r2_bu': r2_bu,
        'mae_item': mae_item,
        'rmse_item': rmse_item,
        'r2_item': r2_item
    }

if __name__ == '__main__':
    try:
        from pipeline.preprocessing import load_and_prepare_views
        from pipeline.feature_engineering import run_feature_engineering_phase
    except (ImportError, ModuleNotFoundError):
        from preprocessing import load_and_prepare_views
        from feature_engineering import run_feature_engineering_phase
    views = load_and_prepare_views()
    features_data = run_feature_engineering_phase(views['items_df'], views['traffic_df'])
    run_predictive_phase(features_data)
