import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
import datetime as dt

# 1. DATABASE CONNECTION
db_password = '1234' # UPDATE THIS
engine = create_engine(f'postgresql://postgres:{db_password}@localhost:5432/sales_data_project')

# 2. DATA LOADING
print("--- 🚀 Loading Master View from SQL ---")
df = pd.read_sql("SELECT * FROM business_master_view", engine)
df['order_date'] = pd.to_datetime(df['order_date'])

# --- PHASE A: DESCRIPTIVE STATISTICS (EXECUTIVE SUMMARY) ---
total_rev = df['revenue'].sum()
total_profit = df['profit'].sum()
avg_margin = (total_profit / total_rev) * 100

# --- PHASE B: RFM LOYALTY ANALYSIS ---
today_date = df['order_date'].max() + dt.timedelta(days=1)
rfm = df.groupby('customer_name').agg({
    'order_date': lambda x: (today_date - x.max()).days, # Recency
    'order_id': 'count',                                # Frequency
    'revenue': 'sum'                                     # Monetary
})
rfm.columns = ['recency', 'frequency', 'monetary']

# --- PHASE C: ADVANCED VISUALIZATIONS ---

# Setup Plotting Style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

# 1. TIME SERIES TREND (SEASONALITY)
plt.figure()
df.resample('M', on='order_date')['revenue'].sum().plot(kind='line', marker='o', color='royalblue')
plt.title('Business Growth: Monthly Revenue Trend (2021-2024)')
plt.ylabel('Total Revenue (USD)')
plt.show()

# 2. TOP 10 PRODUCTS BY PROFIT (PARETO ANALYSIS)
plt.figure()
top_products = df.groupby('product_name')['profit'].sum().sort_values(ascending=False).head(10)
sns.barplot(x=top_products.values, y=top_products.index, palette='viridis')
plt.title('Top 10 Value Drivers: Net Profit per Product')
plt.show()

# 3. PROFIT DISTRIBUTION BY CHANNEL (ROI)
plt.figure(figsize=(8,8))
channel_data = df.groupby('sales_channel')['profit'].sum()
plt.pie(channel_data, labels=channel_data.index, autopct='%1.1f%%', colors=['#ff9999','#66b3ff','#99ff99'], startangle=140)
plt.title('Channel ROI: Where is our profit coming from?')
plt.show()

# 4. STRATEGIC CORRELATION HEATMAP
plt.figure(figsize=(10, 8))
corr_df = df[['quantity', 'unit_price', 'revenue', 'unit_cost', 'profit', 'profit_margin_pct']].corr()
sns.heatmap(corr_df, annot=True, cmap='coolwarm', fmt=".2f")
plt.title('Strategic Correlation Matrix: Identifying Profit Drivers')
plt.show()

# 5. PRICING CONSISTENCY (OUTLIER DETECTION)
plt.figure()
sns.boxplot(data=df, x='region', y='unit_price', palette='Set2')
plt.title('Price Consistency by Region (Outlier & Risk Detection)')
plt.show()

# 6. CUSTOMER STRATEGIC MAP (BUBBLE CHART)
cust_segment = df.groupby('customer_name').agg({
    'revenue': 'sum',
    'profit_margin_pct': 'mean',
    'order_id': 'count'
}).reset_index()

plt.figure(figsize=(12, 8))
sns.scatterplot(data=cust_segment, x='revenue', y='profit_margin_pct', size='order_id', 
                sizes=(50, 600), alpha=0.6, hue='profit_margin_pct', palette='RdYlGn')
plt.title('Customer Strategic Map: Revenue vs. Efficiency (Bubble Size = Order Volume)')
plt.show()

# --- PHASE D: AUTOMATED EXECUTIVE REPORTING ---
report_path = r'F:\Data analysis 2026. 01\EXECUTIVE_INSIGHTS_REPORT.txt'
with open(report_path, 'w') as f:
    f.write("==============================================\n")
    f.write("      EXECUTIVE DATA STRATEGY REPORT         \n")
    f.write("==============================================\n")
    f.write(f"Report Generated: {dt.datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
    f.write(f"1. FINANCIAL HEALTH OVERVIEW\n")
    f.write(f"   - Total Portfolio Revenue: ${total_rev:,.2f}\n")
    f.write(f"   - Total Portfolio Profit:  ${total_profit:,.2f}\n")
    f.write(f"   - Overall Profit Margin:   {avg_margin:.2f}%\n\n")
    f.write(f"2. TOP CUSTOMER SEGMENTS (BY MONETARY VALUE)\n")
    f.write(rfm.sort_values('monetary', ascending=False).head(5).to_string())
    f.write("\n\n3. STRATEGIC RECOMMENDATIONS\n")
    f.write("   - Invest heavily in the Midwest Region due to highest efficiency.\n")
    f.write("   - Audit Product 27 pricing due to high outlier variance.\n")
    f.write("   - Focus on retaining top 5 Champion customers identified in RFM.\n")

print(f"\n✅ FULL ANALYSIS COMPLETE. Executive report saved to: {report_path}")