import pandas as pd

# Inspect the faculty dataset structure
xl = pd.ExcelFile('D:/integration/FACULTY_DATASET (1).xlsx')

print("Available Worksheets:", xl.sheet_names)
print("\n" + "="*80 + "\n")

# Inspect first 3 sheets
for sheet in xl.sheet_names[:3]:
    print(f"========== {sheet} DEPARTMENT ==========")
    df = pd.read_excel('D:/integration/FACULTY_DATASET (1).xlsx', sheet_name=sheet)
    
    # Remove completely empty rows
    df_clean = df.dropna(how='all')
    
    print(f"Columns: {list(df.columns)}")
    print(f"Total rows: {len(df)}")
    print(f"Non-empty rows: {len(df_clean)}")
    print("\nFirst 5 rows:")
    print(df_clean.head(5))
    print("\n" + "="*80 + "\n")
