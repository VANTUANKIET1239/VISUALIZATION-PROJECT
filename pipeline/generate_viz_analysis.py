"""
Master Orchestrator Pipeline for Korean Restaurant Data Visualization & Analytics
Coordinates:
- Step 0: Data Ingestion & Preprocessing Diagnostics (pipeline/preprocessing.py)
- Step 1 & 2: Descriptive & Exploratory Analysis (pipeline/eda.py)
- Step 3a: Multi-Level Feature Engineering & Splitting (pipeline/feature_engineering.py)
- Step 3b: Predictive Regression, Tuning & Diagnostics (pipeline/predictive.py)
- Step 4: Prescriptive Analytics & Decision Strategy (pipeline/prescriptive.py)
- Step 5: Executive Dashboard Storyboard & Web Data Sync (pipeline/dashboard_export.py)

Usage:
    python pipeline/generate_viz_analysis.py                # Run all phases end-to-end
    python pipeline/generate_viz_analysis.py --step all      # Run all phases end-to-end
    python pipeline/generate_viz_analysis.py --step preprocessing
    python pipeline/generate_viz_analysis.py --step eda
    python pipeline/generate_viz_analysis.py --step features
    python pipeline/generate_viz_analysis.py --step predictive
    python pipeline/generate_viz_analysis.py --step prescriptive
    python pipeline/generate_viz_analysis.py --step dashboard
"""

import os
import sys
import argparse

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Ensure parent directory is on sys.path so pipeline package can be imported directly
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from pipeline.config import clean_output_dir
from pipeline.preprocessing import run_preprocessing_phase
from pipeline.eda import run_eda_phase
from pipeline.feature_engineering import run_feature_engineering_phase
from pipeline.predictive import run_predictive_phase
from pipeline.prescriptive import run_prescriptive_phase
from pipeline.dashboard_export import run_dashboard_phase


def parse_args():
    parser = argparse.ArgumentParser(
        description="Korean Restaurant Business Intelligence & Demand Forecasting Pipeline"
    )
    parser.add_argument(
        '--step',
        type=str,
        default='all',
        choices=['all', 'preprocessing', 'eda', 'features', 'predictive', 'prescriptive', 'dashboard'],
        help="Specify which pipeline phase to execute (default: all)"
    )
    return parser.parse_args()


def main():
    args = parse_args()
    step = args.step.lower()

    print("=" * 80)
    print("KOREAN RESTAURANT DATA VISUALIZATION & ANALYTICS PIPELINE")
    print(f"Target Execution Step: {step.upper()}")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # Phase 0: Preprocessing & Data Loading
    # -------------------------------------------------------------------------
    clean_charts = (step in ['all', 'preprocessing'])
    views = run_preprocessing_phase(clean_charts=clean_charts)

    if step == 'preprocessing':
        print("\n[DONE] Preprocessing diagnostics completed.")
        return

    # -------------------------------------------------------------------------
    # Phase 1 & 2: Descriptive & Exploratory Data Analysis (EDA)
    # -------------------------------------------------------------------------
    if step in ['all', 'eda']:
        run_eda_phase(views)
        if step == 'eda':
            print("\n[DONE] Exploratory Data Analysis completed.")
            return

    # -------------------------------------------------------------------------
    # Phase 3a: Feature Engineering & Chronological Split
    # -------------------------------------------------------------------------
    features_data = None
    if step in ['all', 'features', 'predictive', 'prescriptive', 'dashboard']:
        features_data = run_feature_engineering_phase(views['items_df'], views['traffic_df'])
        if step == 'features':
            print("\n[DONE] Feature Engineering completed.")
            return

    # -------------------------------------------------------------------------
    # Phase 3b: Multi-Level Predictive Modeling & Diagnostics
    # -------------------------------------------------------------------------
    predictive_results = None
    if step in ['all', 'predictive', 'prescriptive', 'dashboard']:
        predictive_results = run_predictive_phase(features_data)
        if step == 'predictive':
            print("\n[DONE] Predictive Modeling & Evaluation completed.")
            return

    # -------------------------------------------------------------------------
    # Phase 4: Prescriptive Analytics & Strategic Actions
    # -------------------------------------------------------------------------
    prescriptive_results = None
    if step in ['all', 'prescriptive', 'dashboard']:
        prescriptive_results = run_prescriptive_phase(views, predictive_results)
        if step == 'prescriptive':
            print("\n[DONE] Prescriptive Analytics completed.")
            return

    # -------------------------------------------------------------------------
    # Phase 5: Dashboard Storyboard & Web Data Synchronization
    # -------------------------------------------------------------------------
    if step in ['all', 'dashboard']:
        run_dashboard_phase(views, predictive_results, prescriptive_results)
        if step == 'dashboard':
            print("\n[DONE] Dashboard Storyboard & data.js sync completed.")
            return

    print("\n" + "=" * 80)
    print("=== ALL PIPELINE PHASES EXECUTED SUCCESSFULLY! ===")
    print("=" * 80)


if __name__ == '__main__':
    main()
