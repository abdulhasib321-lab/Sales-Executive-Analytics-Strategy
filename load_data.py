import pandas as pd
from sqlalchemy import create_engine

# --- SETTINGS ---
db_password = '1234' # Your SQL Password
file_path = r'F:\Data analysis 2026. 01\Regional Sales Dataset.xlsx'

# Create the connection to your SQL database
engine = create_engine(f'postgresql://postgres:{db_password}@localhost:5432/sales_data_project')

# List of sheets to import
sheets = ['Sales Orders', 'Customers', 'Regions', 'State Regions', 'Products', '2024 Budgets']

print("--- 🚀 Starting Data Pipeline: Excel to SQL ---")

for sheet in sheets:
    try:
        df = pd.read_excel(file_path, sheet_name=sheet)
        table_name = sheet.lower().replace(' ', '_')
        df.to_sql(table_name, engine, if_exists='replace', index=False)
        print(f"✅ Success: Table '{table_name}' migrated.")
    except Exception as e:
        print(f"❌ Error loading {sheet}: {e}")

print("--- 🎉 All Data Pipeline Tasks Finished ---")
