import zipfile, os
import pandas as pd

path = r'c:\Users\PC\Downloads\VIZ\Data\raw_data.xlsx'
fixed_path = r'c:\Users\PC\Downloads\VIZ\Data\raw_data_fixed.xlsx'

with zipfile.ZipFile(path, 'r') as z_in:
    with zipfile.ZipFile(fixed_path, 'w') as z_out:
        for item in z_in.infolist():
            data = z_in.read(item.filename)
            if item.filename.endswith('.xml') or item.filename.endswith('.rels'):
                data_str = data.decode('utf-8', errors='ignore')
                data_str = data_str.replace('http://purl.oclc.org/ooxml/spreadsheetml/main', 'http://schemas.openxmlformats.org/spreadsheetml/2006/main')
                data_str = data_str.replace('http://purl.oclc.org/ooxml/officeDocument/relationships', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships')
                data_str = data_str.replace('conformance="strict"', '')
                data = data_str.encode('utf-8')
            z_out.writestr(item, data)

xls = pd.ExcelFile(fixed_path)
print('Fixed Sheet names:', xls.sheet_names)

for s in xls.sheet_names:
    df = pd.read_excel(xls, sheet_name=s)
    print(f'\n=== Sheet: {s} === Shape: {df.shape}')
    print('Columns:', df.columns.tolist())
    print(df.head(3))
    print('\nMissing count:\n', df.isnull().sum())
