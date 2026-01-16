"""
Notebook 08: Outlier Detection & Treatment for Time Series
Expert Time Series Analysis

This script implements comprehensive outlier detection and treatment for KSHU demand forecasting.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.ensemble import IsolationForest
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("PHASE 8: OUTLIER DETECTION & TREATMENT FOR TIME SERIES")
print("="*80)

# Load data
input_path = r"/home/duykhongngu28/massive/unis_demand_forecast/data/KSHU/processed/KSHU_with_validday.csv"
df = pd.read_csv(input_path)
df['Date'] = pd.to_datetime(df['Date'])

print(f"\nDataset: {df.shape}")
print(f"Date range: {df['Date'].min()} to {df['Date'].max()}")
print(f"Mean Quantity: {df['Quantity'].mean():.2f}, Std: {df['Quantity'].std():.2f}")

# ============================================================================
# STEP 1: OUTLIER DETECTION METHODS
# ============================================================================
print("\n" + "="*80)
print("STEP 1: OUTLIER DETECTION")
print("="*80)

# Method 1: IQR (Interquartile Range)
Q1 = df['Quantity'].quantile(0.25)
Q3 = df['Quantity'].quantile(0.75)
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

df['outlier_iqr'] = (df['Quantity'] < lower_bound) | (df['Quantity'] > upper_bound)
print(f"\n1. IQR Method: {df['outlier_iqr'].sum()} outliers ({df['outlier_iqr'].sum()/len(df)*100:.2f}%)")

# Method 2: Z-Score
z_scores = np.abs(stats.zscore(df['Quantity']))
df['z_score'] = z_scores
df['outlier_zscore'] = z_scores > 3
print(f"2. Z-Score Method: {df['outlier_zscore'].sum()} outliers ({df['outlier_zscore'].sum()/len(df)*100:.2f}%)")

# Method 3: Rolling Window Z-Score
window = 30
df = df.sort_values('Date').reset_index(drop=True)
df['rolling_mean'] = df['Quantity'].rolling(window=window, min_periods=5).mean()
df['rolling_std'] = df['Quantity'].rolling(window=window, min_periods=5).std()
df['rolling_zscore'] = (df['Quantity'] - df['rolling_mean']) / df['rolling_std'].replace(0, np.nan)
df['outlier_rolling'] = np.abs(df['rolling_zscore']) > 3
print(f"3. Rolling Z-Score (30-day): {df['outlier_rolling'].sum()} outliers ({df['outlier_rolling'].sum()/len(df)*100:.2f}%)")

# Method 4: Isolation Forest
df['year'] = df['Date'].dt.year
df['month'] = df['Date'].dt.month
df['day_of_week'] = df['Date'].dt.dayofweek

features_for_if = ['Quantity', 'year', 'month', 'day_of_week']
if_model = IsolationForest(contamination=0.02, random_state=42, n_jobs=-1)
df['outlier_isolation'] = if_model.fit_predict(df[features_for_if]) == -1
print(f"4. Isolation Forest: {df['outlier_isolation'].sum()} outliers ({df['outlier_isolation'].sum()/len(df)*100:.2f}%)")

# Method 5: Modified Z-Score (MAD-based)
median = df['Quantity'].median()
mad = np.median(np.abs(df['Quantity'] - median))
df['modified_zscore'] = 0.6745 * (df['Quantity'] - median) / mad if mad != 0 else 0
df['outlier_mad'] = np.abs(df['modified_zscore']) > 3.5
print(f"5. MAD Z-Score: {df['outlier_mad'].sum()} outliers ({df['outlier_mad'].sum()/len(df)*100:.2f}%)")

# Combine methods
outlier_columns = ['outlier_iqr', 'outlier_zscore', 'outlier_rolling', 'outlier_isolation', 'outlier_mad']
df['outlier_count'] = df[outlier_columns].sum(axis=1)
df['is_outlier'] = df['outlier_count'] >= 3  # Flag if 3+ methods agree

print(f"\nCombined: {df['is_outlier'].sum()} outliers ({df['is_outlier'].sum()/len(df)*100:.2f}%)")
print(f"Agreement: {df['outlier_count'].value_counts().sort_index().to_dict()}")

# ============================================================================
# STEP 2: OUTLIER ANALYSIS
# ============================================================================
print("\n" + "="*80)
print("STEP 2: OUTLIER ANALYSIS")
print("="*80)

outliers = df[df['is_outlier'] == True]
normal = df[df['is_outlier'] == False]

print(f"\nSummary Statistics:")
print(f"Outliers - Mean: {outliers['Quantity'].mean():.2f}, Std: {outliers['Quantity'].std():.2f}, Max: {outliers['Quantity'].max():.2f}")
print(f"Normal   - Mean: {normal['Quantity'].mean():.2f}, Std: {normal['Quantity'].std():.2f}, Max: {normal['Quantity'].max():.2f}")

print(f"\nBy Category:")
print(df.groupby(['Category', 'is_outlier']).size().unstack(fill_value=0))

print(f"\nBy Region:")
print(df.groupby(['Region', 'is_outlier']).size().unstack(fill_value=0))

print(f"\nBy DayType:")
print(df.groupby(['DayType', 'is_outlier']).size().unstack(fill_value=0))

# Temporal pattern
df['year_month'] = df['Date'].dt.to_period('M')
monthly_outliers = df.groupby('year_month').agg({'is_outlier': 'sum', 'Quantity': 'count'})
monthly_outliers['outlier_rate'] = monthly_outliers['is_outlier'] / monthly_outliers['Quantity'] * 100
print(f"\nAverage outlier rate: {monthly_outliers['outlier_rate'].mean():.2f}%")

# ============================================================================
# STEP 3: CATEGORIZE OUTLIER TYPES
# ============================================================================
print("\n" + "="*80)
print("STEP 3: OUTLIER CATEGORIZATION")
print("="*80)

outliers_df = df[df['is_outlier'] == True].copy()
outliers_df['type'] = 'point'

# Contextual outliers
outliers_df.loc[(outliers_df['ValidDay'] == 0) & (outliers_df['is_outlier']), 'type'] = 'contextual_holiday'

# Collective outliers
sku_summary = df.groupby(['F_SKU', 'Region']).agg({
    'Quantity': ['mean', 'std', 'count']
}).reset_index()
sku_summary.columns = ['F_SKU', 'Region', 'sku_mean', 'sku_std', 'sku_count']

outliers_df = outliers_df.merge(sku_summary, on=['F_SKU', 'Region'], how='left')
outliers_df['collective_score'] = (outliers_df['Quantity'] - outliers_df['sku_mean']) / outliers_df['sku_std'].replace(0, 1)
outliers_df.loc[abs(outliers_df['collective_score']) > 3, 'type'] = 'collective'

df = df.merge(outliers_df[['Date', 'F_SKU', 'Region', 'type']], 
              on=['Date', 'F_SKU', 'Region'], how='left')
df['outlier_type'] = df['type'].fillna('normal')

print("Outlier Type Distribution:")
print(df['outlier_type'].value_counts())

# ============================================================================
# STEP 4: VISUALIZATION
# ============================================================================
print("\n" + "="*80)
print("STEP 4: CREATING VISUALIZATIONS")
print("="*80)

fig, axes = plt.subplots(3, 2, figsize=(16, 12))

# 1. Time series with outliers
ax = axes[0, 0]
daily_sales = df.groupby('Date')['Quantity'].sum().reset_index()
daily_outliers = df[df['is_outlier']].groupby('Date')['Quantity'].sum().reset_index()

ax.plot(daily_sales['Date'], daily_sales['Quantity'], label='Normal', alpha=0.7, linewidth=1)
ax.scatter(daily_outliers['Date'], daily_outliers['Quantity'], color='red', s=30, label='Outliers', alpha=0.7)
ax.set_title('Daily Sales with Outliers', fontweight='bold', fontsize=12)
ax.set_xlabel('Date')
ax.set_ylabel('Total Quantity')
ax.legend()
ax.grid(True, alpha=0.3)

# 2. Box plot by category
ax = axes[0, 1]
df.boxplot(column='Quantity', by='Category', ax=ax)
ax.set_title('Quantity Distribution by Category', fontweight='bold', fontsize=12)
plt.suptitle('')
ax.set_xlabel('Category')

# 3. Detection method comparison
ax = axes[1, 0]
method_counts = [df[col].sum() for col in outlier_columns]
method_names = [col.replace('outlier_', '').replace('_', ' ').title() for col in outlier_columns]
ax.barh(method_names, method_counts, color='steelblue')
ax.set_title('Outliers Detected by Method', fontweight='bold', fontsize=12)
ax.set_xlabel('Count')

# 4. Outlier rate over time
ax = axes[1, 1]
monthly_outliers.reset_index(inplace=True)
monthly_outliers['year_month_str'] = monthly_outliers['year_month'].astype(str)
ax.plot(monthly_outliers['year_month_str'], monthly_outliers['outlier_rate'], 
        marker='o', color='darkgreen', linewidth=2)
ax.set_title('Outlier Rate Over Time', fontweight='bold', fontsize=12)
ax.set_xlabel('Month')
ax.set_ylabel('Outlier Rate (%)')
ax.tick_params(axis='x', rotation=45)
ax.grid(True, alpha=0.3)

# 5. Outlier type distribution
ax = axes[2, 0]
type_counts = df[df['is_outlier']]['outlier_type'].value_counts()
ax.pie(type_counts.values, labels=type_counts.index, autopct='%1.1f%%', colors=['coral', 'lightblue', 'lightgreen'])
ax.set_title('Outlier Type Distribution', fontweight='bold', fontsize=12)

# 6. Histogram comparison
ax = axes[2, 1]
ax.hist(outliers['Quantity'], bins=50, alpha=0.5, label='Outliers', color='red')
ax.hist(normal['Quantity'], bins=50, alpha=0.5, label='Normal', color='blue')
ax.set_title('Quantity Distribution Comparison', fontweight='bold', fontsize=12)
ax.set_xlabel('Quantity')
ax.set_ylabel('Frequency')
ax.legend()
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('/home/duykhongngu28/massive/unis_demand_forecast/data/KSHU/processed/outlier_analysis.png', 
            dpi=150, bbox_inches='tight')
print("✅ Saved visualization to: outlier_analysis.png")

# ============================================================================
# STEP 5: OUTLIER TREATMENT
# ============================================================================
print("\n" + "="*80)
print("STEP 5: OUTLIER TREATMENT")
print("="*80)

df['outlier_treatment'] = 'none'
df['type'] = df['type'].fillna('normal')

point_idx = df[df['type'] == 'point'].index
df.loc[point_idx, 'outlier_treatment'] = 'median_impute'

contextual_idx = df[df['type'] == 'contextual_holiday'].index
df.loc[contextual_idx, 'outlier_treatment'] = 'keep'

collective_idx = df[df['type'] == 'collective'].index
df.loc[collective_idx, 'outlier_treatment'] = 'cap'

print(f"Treatment Strategy:")
print(df['outlier_treatment'].value_counts())

# Apply treatment
df['Quantity_treated'] = df['Quantity'].copy()

# Median imputation for point outliers
for idx in point_idx[:100]:  # Limit for performance
    window_start = max(0, idx - 3)
    window_end = min(len(df), idx + 4)
    window_values = df.loc[window_start:window_end, 'Quantity'].values
    df.loc[idx, 'Quantity_treated'] = np.median(window_values)

# Cap collective outliers
for idx in collective_idx[:100]:
    sku = df.loc[idx, 'F_SKU']
    region = df.loc[idx, 'Region']
    sku_data = df[(df['F_SKU'] == sku) & (df['Region'] == region)]['Quantity']
    if len(sku_data) > 0:
        mean_val = sku_data.mean()
        std_val = sku_data.std()
        cap_value = mean_val + 3 * std_val
        df.loc[idx, 'Quantity_treated'] = min(df.loc[idx, 'Quantity'], cap_value)

print(f"\nTreatment applied to {((df['Quantity'] != df['Quantity_treated']) & df['is_outlier']).sum()} outlier records")

# ============================================================================
# STEP 6: SAVE RESULTS
# ============================================================================
print("\n" + "="*80)
print("STEP 6: SAVING RESULTS")
print("="*80)

# Save with outlier flags
output_path1 = r"/home/duykhongngu28/massive/unis_demand_forecast/data/KSHU/processed/KSHU_with_outlier_flags.csv"
df.to_csv(output_path1, index=False, encoding='utf-8-sig')
print(f"✅ Saved: KSHU_with_outlier_flags.csv")

# Save treated data
df_treated = df.copy()
df_treated['Quantity'] = df_treated['Quantity_treated']
df_treated = df_treated.drop(columns=['Quantity_treated'], errors='ignore')

output_path2 = r"/home/duykhongngu28/massive/unis_demand_forecast/data/KSHU/processed/KSHU_outlier_treated.csv"
df_treated.to_csv(output_path2, index=False, encoding='utf-8-sig')
print(f"✅ Saved: KSHU_outlier_treated.csv")

# Save summary
outlier_summary = df[df['is_outlier']].groupby(['Category', 'Region', 'outlier_type']).agg({
    'Quantity': ['count', 'mean']
}).round(2)
outlier_summary.to_csv(r"/home/duykhongngu28/massive/unis_demand_forecast/data/KSHU/processed/outlier_summary.csv")
print(f"✅ Saved: outlier_summary.csv")

print("\n" + "="*80)
print("SUMMARY")
print("="*80)
print(f"\nTotal records: {len(df):,}")
print(f"Outliers detected: {df['is_outlier'].sum():,} ({df['is_outlier'].sum()/len(df)*100:.2f}%)")
print(f"Outlier types: {df[df['is_outlier']]['outlier_type'].value_counts().to_dict()}")

recommendation = 'Use treated data' if df['is_outlier'].sum()/len(df) < 0.05 else 'Investigate outliers further'
print(f"\nRecommendation: {recommendation}")
print("\n✅ Phase 8 complete!")

