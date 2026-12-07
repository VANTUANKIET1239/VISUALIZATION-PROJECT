"""
Academic Visual Design System & Pipeline Configuration
Shared tokens, paths, color palettes, and plotting utilities.
"""

import os
import sys
import glob
import matplotlib.pyplot as plt

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Directory Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, 'pipeline', 'charts')
DATA_CSV_PATH = os.path.join(BASE_DIR, 'Data', 'unified_restaurant_data.csv')
DASHBOARD_DATA_JS = os.path.join(BASE_DIR, 'data.js')

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------------------------------------------------
# MINIMALIST ACADEMIC DESIGN SYSTEM & COLOR TOKENS
# ---------------------------------------------------------
NAVY = '#1A365D'        # Main title, structural headers
BLUE = '#2B6CB0'        # Primary series / Direct Aggregate
LIGHT_BLUE = '#63B3ED'  # Secondary / Baseline
CORAL = '#E53E3E'       # Highlight / Bottom-Up / Actual
AMBER = '#D69E2E'       # Accent / Warnings
GREEN = '#38A169'       # Positive / Gradient Boosting
TEAL = '#319795'        # Auxiliary metrics / Features
PURPLE = '#805AD5'      # Online delivery / Modifiers
PINK = '#ED64A6'        # Flavor / Drink variants
GRAY_DARK = '#2D3748'   # Axis & data label text
GRAY_MUTED = '#718096'  # Subtle reference lines
GRAY_BG = '#F7FAFC'     # Background tint
WHITE = '#FFFFFF'

CATEGORY_COLORS = {
    'Chicken': '#2B6CB0',
    'K-Main': '#319795',
    'Sides': '#D69E2E',
    'Burgers': '#E53E3E',
    'Soft Drinks': '#4299E1',
    'Alcohol': '#805AD5',
    'Custom Amount': '#A0AEC0',
    'Bingsu': '#ED64A6',
    'Specials': '#DD6B20',
    'Lunch': '#38A169',
    'K-BBQ': '#C53030'
}

dow_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

# Matplotlib Global Parameters
plt.rcParams['font.sans-serif'] = 'Segoe UI'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.facecolor'] = WHITE
plt.rcParams['axes.facecolor'] = WHITE
plt.rcParams['axes.edgecolor'] = '#CBD5E0'
plt.rcParams['axes.linewidth'] = 1.0
plt.rcParams['grid.color'] = '#EDF2F7'
plt.rcParams['grid.linestyle'] = '--'
plt.rcParams['grid.alpha'] = 0.7

def set_chart_title(ax_or_plt, title_text):
    """Pure data visualization without embedded titles on images for academic reports."""
    pass

def apply_academic_style(ax, title=None, xlabel=None, ylabel=None, grid='y'):
    """Helper function to apply clean academic visual design consistently across charts."""
    if title:
        ax.set_title(title, fontsize=11, fontweight='bold', color=NAVY, pad=10)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=9.5, fontweight='bold', color=NAVY, labelpad=6)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=9.5, fontweight='bold', color=NAVY, labelpad=6)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#CBD5E0')
    ax.spines['bottom'].set_color('#CBD5E0')
    if grid == 'y':
        ax.grid(axis='y', linestyle='--', alpha=0.5, color='#E2E8F0', zorder=0)
    elif grid == 'x':
        ax.grid(axis='x', linestyle='--', alpha=0.5, color='#E2E8F0', zorder=0)
    elif grid == 'both':
        ax.grid(True, linestyle='--', alpha=0.5, color='#E2E8F0', zorder=0)
    ax.tick_params(colors=GRAY_DARK, labelsize=9)

def clear_output_charts():
    """Optional utility to clear old charts before a fresh run."""
    for f in glob.glob(os.path.join(OUTPUT_DIR, '*.png')):
        try:
            os.remove(f)
        except Exception:
            pass

clean_output_dir = clear_output_charts
