import os
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_EXCEL_PATH = os.path.join(BASE_DIR, 'Data', 'raw_data_fixed.xlsx')
CLEAN_EXCEL_PATH = os.path.join(BASE_DIR, 'Data', 'finished_project.xlsx')
OUTPUT_CSV_PATH = os.path.join(BASE_DIR, 'Data', 'unified_restaurant_data.csv')

print("=== CREATING UNIFIED RESTAURANT DATASET CSV ===")

# 1. Load Raw and Clean Sheets
print("1. Loading raw transactions and items...")
xls_raw = pd.ExcelFile(RAW_EXCEL_PATH)
trans_raw = pd.read_excel(xls_raw, 'Transactions Data')
items_raw = pd.read_excel(xls_raw, 'Items Data')

print("2. Loading cleaned items, menu and daily traffic...")
xls_clean = pd.ExcelFile(CLEAN_EXCEL_PATH)
items_clean = pd.read_excel(xls_clean, 'Items Data')
menu_clean = pd.read_excel(xls_clean, 'Items Sales Data')
traffic_clean = pd.read_excel(xls_clean, 'Traffic Summary Data')

# Standardize Date format on all tables
items_raw['Date'] = pd.to_datetime(items_raw['Date']).dt.strftime('%Y-%m-%d')
trans_raw['Date'] = pd.to_datetime(trans_raw['Date']).dt.strftime('%Y-%m-%d')
traffic_clean['Date'] = pd.to_datetime(traffic_clean['Date']).dt.strftime('%Y-%m-%d')
items_clean['Date_str'] = pd.to_datetime(items_clean['Date']).dt.strftime('%Y-%m-%d')

# 3. Mark Exactly Clean vs Voided Items (16,848 Clean vs 207 Voided)
print("3. Marking clean items (16,848) vs voided items (207)...")
r_cum = items_raw.groupby(['Date', 'Item', 'Net Sales', 'Qty']).cumcount()
items_raw['cum_idx'] = r_cum
c_cum = items_clean.groupby(['Date_str', 'Item', 'Net Sales', 'Qty']).cumcount()
items_clean['cum_idx'] = c_cum

clean_keys = set(zip(
    items_clean['Date_str'],
    items_clean['Item'].astype(str),
    items_clean['Net Sales'],
    items_clean['Qty'],
    items_clean['cum_idx']
))

items_raw['Is_Clean_Item'] = [
    tuple(x) in clean_keys for x in zip(
        items_raw['Date'],
        items_raw['Item'].astype(str),
        items_raw['Net Sales'],
        items_raw['Qty'],
        items_raw['cum_idx']
    )
]
items_raw.drop(columns=['cum_idx'], inplace=True)
print(f"   Clean items: {items_raw['Is_Clean_Item'].sum():,}, Voided items: {(~items_raw['Is_Clean_Item']).sum():,}")

# 4. Process Transactions Data
print("4. Processing transactions (7,897 Complete, 45 Voided)...")
trans_raw['Transaction_ID'] = [f'TXN_{i+1:05d}' for i in range(len(trans_raw))]

def derive_payment_method(row):
    if row.get('Card', 0) > 0:
        return 'Card'
    elif row.get('Cash', 0) > 0:
        return 'Cash'
    elif row.get('Other Tender', 0) > 0:
        return 'Other Tender'
    elif row.get('Square Gift Card', 0) > 0:
        return 'Square Gift Card'
    return 'Unspecified'

trans_raw['Payment_Method'] = trans_raw.apply(derive_payment_method, axis=1)

trans_cols_map = {
    'Transaction Status': 'Transaction_Status',
    'Source': 'Source',
    'Dining Option': 'Dining_Option',
    'Gross Sales': 'Order_Gross_Sales',
    'Discounts': 'Order_Discounts',
    'Net Sales': 'Order_Net_Sales',
    'Tax': 'Order_Tax',
    'Partial Refunds': 'Order_Refunds',
    'Total Collected': 'Order_Total_Collected',
    'Card': 'Order_Card',
    'Cash': 'Order_Cash',
    'Other Tender': 'Order_Other_Tender',
    'Fees': 'Order_Fees',
    'Net Total': 'Order_Net_Total',
    'Refund Reason': 'Refund_Reason',
    'Discount Name': 'Discount_Name',
    'Details': 'Order_Details',
    'Description': 'Order_Description'
}
trans_selected = trans_raw[['Date', 'Time', 'Transaction_ID', 'Payment_Method'] + list(trans_cols_map.keys())].rename(columns=trans_cols_map)

# 5. Match Items with Transactions
print("5. Matching 17,055 items to 7,942 transactions...")
dup_times = trans_selected[trans_selected.duplicated(subset=['Date', 'Time'], keep=False)][['Date', 'Time']].drop_duplicates()
dup_keys = set(zip(dup_times['Date'], dup_times['Time']))

# Non-duplicate times
items_raw['is_dup_time'] = [tuple(x) in dup_keys for x in zip(items_raw['Date'], items_raw['Time'])]
is_dup_trans = np.array([tuple(x) in dup_keys for x in zip(trans_selected['Date'], trans_selected['Time'])])

trans_non_dup = trans_selected[~is_dup_trans].copy()
items_non_dup = items_raw[~items_raw['is_dup_time']].copy()

m_non_dup = pd.merge(items_non_dup, trans_non_dup, on=['Date', 'Time'], how='left')

# Duplicate times matching
items_dup = items_raw[items_raw['is_dup_time']].copy()
for c in trans_selected.columns:
    if c not in items_dup.columns:
        items_dup[c] = pd.Series(index=items_dup.index, dtype='object')
matched_dup_list = []

for _, r in dup_times.iterrows():
    d, t = r['Date'], r['Time']
    t_sub = trans_selected[(trans_selected['Date'] == d) & (trans_selected['Time'] == t)]
    i_sub = items_dup[(items_dup['Date'] == d) & (items_dup['Time'] == t)].copy()
    
    for _, tr in t_sub.iterrows():
        opt = tr['Dining_Option']
        if pd.notnull(opt):
            mask = (i_sub['Dining Option'] == opt)
        else:
            mask = (i_sub['Dining Option'].isnull())
        for c in trans_selected.columns:
            if c not in ['Date', 'Time']:
                i_sub.loc[mask, c] = tr[c]
    matched_dup_list.append(i_sub)

m_dup = pd.concat(matched_dup_list)
items_matched = pd.concat([m_non_dup, m_dup]).drop(columns=['is_dup_time'])

# 6. Append the Transactions without Line Items
matched_txn_ids = set(items_matched['Transaction_ID'].dropna())
unmatched_txns = trans_selected[~trans_selected['Transaction_ID'].isin(matched_txn_ids)].copy()
unmatched_txns['Is_Clean_Item'] = False
print(f"   Appending {len(unmatched_txns)} transactions without line items...")

for col in items_matched.columns:
    if col not in unmatched_txns.columns:
        unmatched_txns[col] = np.nan

unified_df = pd.concat([items_matched, unmatched_txns], ignore_index=True)

# Also append any calendar dates in traffic that have no transactions (to preserve all 365 days of traffic)
operating_dates = set(unified_df['Date'].dropna())
non_operating_traffic = traffic_clean[~traffic_clean['Date'].isin(operating_dates)].copy()
print(f"   Appending {len(non_operating_traffic)} non-operating calendar dates with traffic summary...")

traffic_rows = []
for _, r in non_operating_traffic.iterrows():
    row_dict = {c: np.nan for c in unified_df.columns}
    row_dict['Date'] = r['Date']
    row_dict['Visits'] = r['Visits']
    row_dict['Uniques'] = r['Uniques']
    row_dict['Is_Clean_Item'] = False
    traffic_rows.append(row_dict)

if traffic_rows:
    unified_df = pd.concat([unified_df, pd.DataFrame(traffic_rows)], ignore_index=True)

# 7. Standardize Item Columns
print("7. Standardizing item and pricing attributes...")
items_cols_map = {
    'Price Point Name': 'Price_Point_Name',
    'Modifiers Applied': 'Modifiers_Applied',
    'Product Sales': 'Line_Product_Sales',
    'Discounts': 'Line_Discounts',
    'Net Sales': 'Line_Net_Sales',
    'Tax': 'Line_Tax',
    'Gross Sales': 'Line_Gross_Sales'
}
unified_df.rename(columns=items_cols_map, inplace=True)
unified_df['Price_Point_Name_Clean'] = unified_df['Price_Point_Name'].fillna('Regular')

# Clean category mapping from items_clean
item_cat_map = items_clean[['Item', 'Category']].drop_duplicates().set_index('Item')['Category'].to_dict()

def resolve_category(item, existing_cat):
    if pd.isnull(item):
        return np.nan
    base = str(item).replace(' (Voided)', '').strip()
    if base in item_cat_map:
        return item_cat_map[base]
    if item in item_cat_map:
        return item_cat_map[item]
    if pd.notnull(existing_cat) and existing_cat in ['Chicken', 'K-Main', 'Sides', 'Burgers', 'Soft Drinks', 'Alcohol', 'Custom Amount', 'Bingsu', 'Specials', 'Lunch', 'K-BBQ']:
        return existing_cat
    return 'Sides'

unified_df['Category'] = [resolve_category(i, c) for i, c in zip(unified_df['Item'], unified_df['Category'])]

# 8. Merge with Menu Benchmark Data (157 clean items)
print("8. Merging with 157 menu product benchmark metrics...")
raw_sale = pd.read_excel(xls_raw, 'Items Sale Data')
unified_df['Raw_Menu_Category'] = pd.Series(raw_sale['Category'].values, index=unified_df.index[:len(raw_sale)], dtype='object')

menu_clean_df = menu_clean.copy()
menu_cols_map = {
    'Item Name': 'Menu_Item_Name',
    'Item Variation': 'Menu_Item_Variation',
    'Items Sold': 'Menu_Items_Sold',
    'Product Sales': 'Menu_Product_Sales',
    'Items Refunded': 'Menu_Items_Refunded',
    'Refunds': 'Menu_Refunds',
    'Discounts & Comps': 'Menu_Discounts_Comps',
    'Net Sales': 'Menu_Net_Sales',
    'Tax': 'Menu_Tax',
    'Gross Sales': 'Menu_Gross_Sales'
}
menu_clean_df.rename(columns=menu_cols_map, inplace=True)

def normalize_item_name(name):
    if pd.isnull(name):
        return ''
    s = str(name).strip()
    if s.lower() == 'beef bulgogi stew (2-3 servings)':
        return 'Beef Bulgogi Stew (2-3 servings)'
    return s

unified_df['join_item'] = unified_df['Item'].apply(normalize_item_name)
menu_clean_df['join_item'] = menu_clean_df['Menu_Item_Name'].apply(normalize_item_name)

unified_df['join_var'] = unified_df['Price_Point_Name_Clean']
unified_df.loc[unified_df['Item'] == 'Custom Amount', 'join_var'] = 'Custom Amount'
menu_clean_df['join_var'] = menu_clean_df['Menu_Item_Variation']

unified_df = pd.merge(
    unified_df,
    menu_clean_df.drop(columns=['Category']),
    on=['join_item', 'join_var'],
    how='left'
).drop(columns=['join_item', 'join_var'])

# 9. Merge with Daily Traffic Data (for operating dates)
print("9. Merging with daily traffic summary...")
traffic_map_visits = traffic_clean.set_index('Date')['Visits'].to_dict()
traffic_map_uniques = traffic_clean.set_index('Date')['Uniques'].to_dict()

# If Visits is null, fill from map
unified_df['Visits'] = unified_df['Date'].map(traffic_map_visits).fillna(0).astype(int)
unified_df['Uniques'] = unified_df['Date'].map(traffic_map_uniques).fillna(0).astype(int)

# 10. Temporal & Calendar Features
print("10. Generating temporal and calendar features...")
time_series = pd.to_datetime(unified_df['Time'].astype(str), format='%H:%M:%S', errors='coerce')
unified_df['Hour'] = time_series.dt.hour.fillna(-1).astype(int)

date_series = pd.to_datetime(unified_df['Date'])
unified_df['Day_of_Week'] = date_series.dt.day_name()
unified_df['Day_of_Week_Num'] = date_series.dt.dayofweek
unified_df['Is_Weekend'] = unified_df['Day_of_Week_Num'].isin([5, 6]).astype(int)
unified_df['Month'] = date_series.dt.month

# 11. Column Ordering and Formatting
cols_order = [
    'Transaction_ID', 'Date', 'Time', 'Hour', 'Day_of_Week', 'Day_of_Week_Num', 'Is_Weekend', 'Month',
    'Transaction_Status', 'Source', 'Dining_Option', 'Payment_Method',
    'Order_Gross_Sales', 'Order_Discounts', 'Order_Net_Sales', 'Order_Tax', 'Order_Refunds',
    'Order_Total_Collected', 'Order_Card', 'Order_Cash', 'Order_Other_Tender', 'Order_Fees', 'Order_Net_Total',
    'Refund_Reason', 'Discount_Name',
    'Is_Clean_Item', 'Category', 'Item', 'Qty', 'Price_Point_Name', 'Price_Point_Name_Clean', 'Modifiers_Applied',
    'Line_Product_Sales', 'Line_Discounts', 'Line_Net_Sales', 'Line_Tax', 'Line_Gross_Sales',
    'Menu_Item_Name', 'Menu_Item_Variation', 'Menu_Items_Sold', 'Menu_Product_Sales', 'Menu_Refunds', 'Menu_Discounts_Comps', 'Menu_Net_Sales', 'Menu_Gross_Sales',
    'Raw_Menu_Category',
    'Visits', 'Uniques', 'Order_Details'
]

cols_order = [c for c in cols_order if c in unified_df.columns]
unified_df = unified_df[cols_order].sort_values(['Date', 'Time']).reset_index(drop=True)

# 12. Save to CSV
unified_df.to_csv(OUTPUT_CSV_PATH, index=False)
print(f"\n=== SUCCESS: Unified CSV saved to {OUTPUT_CSV_PATH} ===")
print(f"Total Rows: {len(unified_df):,}")
print(f"Total Unique Transactions: {unified_df['Transaction_ID'].nunique():,}")
print(f"Complete Transactions: {unified_df[unified_df['Transaction_Status']=='Complete']['Transaction_ID'].nunique():,}")
print(f"Voided Transactions: {unified_df[unified_df['Transaction_Status']=='Voided']['Transaction_ID'].nunique():,}")
print(f"Total Line Items: {unified_df['Item'].notnull().sum():,}")
print(f"Clean Line Items: {unified_df['Is_Clean_Item'].sum():,}")
print(f"Voided Line Items: {(unified_df['Item'].notnull() & (~unified_df['Is_Clean_Item'])).sum():,}")
print(f"Unique Calendar Dates: {unified_df['Date'].nunique():,} days")
print(f"File Size: {os.path.getsize(OUTPUT_CSV_PATH) / 1024 / 1024:.2f} MB")
