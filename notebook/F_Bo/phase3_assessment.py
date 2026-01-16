"""
Phase 3 Part 1: Data Quality Assessment Script
This will be converted to notebook later
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("PHASE 3: DATA QUALITY & FORECASTABILITY ASSESSMENT")
print("="*80)

# Load data
input_path = r"/home/duykhongngu28/massive/unis_demand_forecast/data/F_Bo/processed/02_F_Bo_active_3month.csv"
df = pd.read_csv(input_path)
df['Date'] = pd.to_datetime(df['Date'])

print(f"\n✓ Data loaded: {df.shape}")
print(f"✓ Date range: {df['Date'].min()} to {df['Date'].max()}")
print(f"✓ Products: {df['F_SKU'].nunique()}")

# Part 1: Data Quality Assessment
print("\n" + "="*80)
print("PART 1: DATA QUALITY ASSESSMENT")
print("="*80)

print("\n1. Completeness:")
missing = df.isnull().sum()
if missing.sum() == 0:
    print("   ✅ No missing values")
else:
    print(f"   ⚠️ Missing values detected")
    print(missing[missing > 0])

print("\n2. Consistency:")
print(f"   Total sales: {df['Quantity'].sum():,.0f}")
print(f"   Mean: {df['Quantity'].mean():.2f}")
print(f"   Std: {df['Quantity'].std():.2f}")
print(f"   CV: {(df['Quantity'].std() / df['Quantity'].mean()):.2f}")

print("\n✅ Part 1: Data Quality Assessment Complete")
print("\nProceed to Part 2 for pattern analysis...")

# ============================================================================
# PART 2: TEMPORAL PATTERN ANALYSIS
# ============================================================================

print("\n" + "="*80)
print("PART 2: TEMPORAL PATTERN ANALYSIS")
print("="*80)

# 2.1 Daily sales aggregation
print("\n2.1 Daily Sales Summary:")
daily_sales = df.groupby('Date').agg({
    'Quantity': 'sum',
    'F_SKU': 'nunique'
}).reset_index()
daily_sales.columns = ['Date', 'Total_Sales', 'Products_Count']

print(f"   Days in data: {len(daily_sales)}")
print(f"   Avg daily sales: {daily_sales['Total_Sales'].mean():.0f}")
print(f"   Std daily sales: {daily_sales['Total_Sales'].std():.0f}")
print(f"   Min daily: {daily_sales['Total_Sales'].min():.0f}")
print(f"   Max daily: {daily_sales['Total_Sales'].max():.0f}")

# 2.2 Monthly aggregation
print("\n2.2 Monthly Sales Summary:")
df['YearMonth'] = df['Date'].dt.to_period('M')
monthly_sales = df.groupby('YearMonth')['Quantity'].sum().reset_index()
monthly_sales['MonthStr'] = monthly_sales['YearMonth'].astype(str)

print(f"   Months in data: {len(monthly_sales)}")
print(f"   Avg monthly: {monthly_sales['Quantity'].mean():,.0f}")
print(f"   Monthly range: {monthly_sales['Quantity'].min():,.0f} to {monthly_sales['Quantity'].max():,.0f}")

# 2.3 Quarterly aggregation
print("\n2.3 Quarterly Sales Summary:")
df['Quarter'] = df['Date'].dt.to_period('Q')
quarterly_sales = df.groupby('Quarter')['Quantity'].sum().reset_index()
quarterly_sales['QuarterStr'] = quarterly_sales['Quarter'].astype(str)

print(f"   Quarters in data: {len(quarterly_sales)}")
print(f"   Avg quarterly: {quarterly_sales['Quantity'].mean():,.0f}")

# 2.4 Year-over-year comparison
print("\n2.4 Year-over-Year Comparison:")
df['Year'] = df['Date'].dt.year
df['Month'] = df['Date'].dt.month
yearly_monthly = df.groupby(['Year', 'Month'])['Quantity'].sum().reset_index()

print("   Monthly sales by year:")
for year in sorted(yearly_monthly['Year'].unique()):
    year_data = yearly_monthly[yearly_monthly['Year'] == year]
    print(f"   {year}: Avg {year_data['Quantity'].mean():,.0f}, Total {year_data['Quantity'].sum():,.0f}")

# ============================================================================
# PART 2B: SEASONALITY ANALYSIS
# ============================================================================

print("\n" + "="*80)
print("PART 2B: SEASONALITY ANALYSIS")
print("="*80)

# Day of week
print("\n2B.1 Day of Week Pattern:")
dow_sales = df.groupby('Weekday')['Quantity'].mean().sort_values(ascending=False)
print(dow_sales.round(0))

# Month seasonality
print("\n2B.2 Month Seasonality:")
month_sales = df.groupby('Month')['Quantity'].mean().sort_index()
print(month_sales.round(0))

# Quarter seasonality
print("\n2B.3 Quarter Seasonality:")
quarter_sales = df.groupby(df['Date'].dt.quarter)['Quantity'].mean().sort_index()
print(quarter_sales.round(0))

# Working vs non-working days
print("\n2B.4 Working vs Non-Working Days:")
validday_comparison = df.groupby('ValidDay')['Quantity'].mean()
print(f"   Non-Working: {validday_comparison[0]:.0f}")
print(f"   Working:     {validday_comparison[1]:.0f}")
print(f"   Ratio:       {validday_comparison[1] / validday_comparison[0]:.2f}x")

# ============================================================================
# PART 2C: VOLATILITY ANALYSIS
# ============================================================================

print("\n" + "="*80)
print("PART 2C: VOLATILITY ANALYSIS")
print("="*80)

# CV by region
print("\n2C.1 CV by Region:")
cv_by_region = df.groupby('Region').agg({
    'Quantity': ['mean', 'std']
})
cv_by_region.columns = ['mean', 'std']
cv_by_region['CV'] = cv_by_region['std'] / cv_by_region['mean']
print(cv_by_region.sort_values('CV', ascending=False)[['CV']])

# CV by month
print("\n2C.2 CV by Month:")
cv_by_month = df.groupby('Month').agg({
    'Quantity': ['mean', 'std']
})
cv_by_month.columns = ['mean', 'std']
cv_by_month['CV'] = cv_by_month['std'] / cv_by_month['mean']
print(cv_by_month.sort_values('CV', ascending=False)[['CV']])

# Rolling volatility
print("\n2C.3 Rolling 30-Day CV:")
df_sorted = df.sort_values('Date').reset_index(drop=True)
df_sorted['rolling_std_30'] = df_sorted['Quantity'].rolling(window=30, min_periods=5).std()
df_sorted['rolling_mean_30'] = df_sorted['Quantity'].rolling(window=30, min_periods=5).mean()
df_sorted['rolling_cv_30'] = df_sorted['rolling_std_30'] / df_sorted['rolling_mean_30']

print(f"   Mean rolling CV: {df_sorted['rolling_cv_30'].mean():.2f}")
print(f"   Max rolling CV: {df_sorted['rolling_cv_30'].max():.2f}")
print(f"   Min rolling CV: {df_sorted['rolling_cv_30'].min():.2f}")

# ============================================================================
# PART 2D: PRODUCT-LEVEL ANALYSIS
# ============================================================================

print("\n" + "="*80)
print("PART 2D: PRODUCT-LEVEL ANALYSIS")
print("="*80)

product_stats = df.groupby('F_SKU').agg({
    'Quantity': ['sum', 'mean', 'std', 'count'],
    'Date': ['min', 'max'],
    'ProductName': 'first',
    'Region': 'nunique'
}).reset_index()

product_stats.columns = ['F_SKU', 'Total_Sales', 'Mean_Sales', 'Std_Sales', 'Record_Count', 
                         'First_Date', 'Last_Date', 'ProductName', 'Region_Count']

product_stats['CV'] = product_stats['Std_Sales'] / product_stats['Mean_Sales']
product_stats['Days_in_data'] = (product_stats['Last_Date'] - product_stats['First_Date']).dt.days + 1

print(f"\n2D.1 Product Statistics:")
print(f"   Total products: {len(product_stats)}")
print(f"   Avg CV per product: {product_stats['CV'].mean():.2f}")
print(f"   Products with CV > 2: {(product_stats['CV'] > 2).sum()} ({(product_stats['CV'] > 2).sum()/len(product_stats)*100:.1f}%)")

print(f"\n2D.2 Top 10 Products by Total Sales:")
print(product_stats.nlargest(10, 'Total_Sales')[['F_SKU', 'ProductName', 'Total_Sales', 'Mean_Sales', 'CV']].to_string(index=False))

print(f"\n✅ Part 2: Pattern Analysis Complete")
print("\nReady for Part 3: Forecastability Scoring...")

# ============================================================================
# PART 3: FORECASTABILITY SCORING & RECOMMENDATIONS
# ============================================================================

print("\n" + "="*80)
print("PART 3: FORECASTABILITY SCORING & RECOMMENDATIONS")
print("="*80)

# 3.1 Calculate forecastability score for each product
def calculate_forecastability_score(row):
    score = 100
    
    # Penalize high CV
    cv = row['CV']
    if cv > 3:
        score -= 30
    elif cv > 2:
        score -= 20
    elif cv > 1:
        score -= 10
    elif cv > 0.5:
        score -= 5
    
    # Penalize short history
    days = row['Days_in_data']
    if days < 365:
        score -= 20
    elif days < 547:  # 1.5 years
        score -= 10
    elif days < 730:  # 2 years
        score -= 5
    
    # Penalize low sales volume
    mean_sales = row['Mean_Sales']
    if mean_sales < 10:
        score -= 15
    elif mean_sales < 50:
        score -= 10
    elif mean_sales < 100:
        score -= 5
    
    return max(0, score)

product_stats['Forecastability_Score'] = product_stats.apply(calculate_forecastability_score, axis=1)

print("\n3.1 Forecastability Scores:")
print(f"   Mean score: {product_stats['Forecastability_Score'].mean():.1f}")
print(f"   Median score: {product_stats['Forecastability_Score'].median():.1f}")
print(f"   Min score: {product_stats['Forecastability_Score'].min():.1f}")
print(f"   Max score: {product_stats['Forecastability_Score'].max():.1f}")

# Categorize
categories = pd.cut(product_stats['Forecastability_Score'], 
                    bins=[0, 50, 70, 85, 100],
                    labels=['Poor (<50)', 'Moderate (50-70)', 'Good (70-85)', 'Excellent (>85)'])
forecastability_summary = categories.value_counts().sort_index()

print("\n3.2 Forecastability Categories:")
for cat, count in forecastability_summary.items():
    pct = count / len(product_stats) * 100
    print(f"   {cat}: {count} products ({pct:.1f}%)")

print("\n3.3 Top 10 Most Forecastable Products:")
top_forecastable = product_stats.nlargest(10, 'Forecastability_Score')[['F_SKU', 'ProductName', 'Forecastability_Score', 'CV', 'Mean_Sales', 'Days_in_data']]
print(top_forecastable.to_string(index=False))

print("\n3.4 Bottom 10 Least Forecastable Products:")
bottom_forecastable = product_stats.nsmallest(10, 'Forecastability_Score')[['F_SKU', 'ProductName', 'Forecastability_Score', 'CV', 'Mean_Sales', 'Days_in_data']]
print(bottom_forecastable.to_string(index=False))

# ============================================================================
# PART 3B: DATA QUALITY SCORECARD
# ============================================================================

print("\n" + "="*80)
print("PART 3B: DATA QUALITY SCORECARD")
print("="*80)

def score_completeness():
    missing = df.isnull().sum().sum()
    if missing == 0:
        return 100
    else:
        pct = missing / (len(df) * len(df.columns)) * 100
        return max(0, 100 - pct * 10)

def score_consistency():
    score = 100
    negative_qty = (df['Quantity'] < 0).sum()
    if negative_qty > 0:
        score -= 10
    return score

def score_volatility():
    cv_overall = df['Quantity'].std() / df['Quantity'].mean()
    if cv_overall < 0.5:
        return 100
    elif cv_overall < 1:
        return 90
    elif cv_overall < 2:
        return 75
    elif cv_overall < 3:
        return 60
    else:
        return 40

def score_coverage():
    total_days = (df['Date'].max() - df['Date'].min()).days
    if total_days >= 730:
        return 100
    elif total_days >= 547:
        return 85
    elif total_days >= 365:
        return 70
    else:
        return 50

quality_scorecard = pd.DataFrame({
    'Aspect': ['Completeness', 'Consistency', 'Volatility', 'Temporal Coverage'],
    'Score': [
        score_completeness(),
        score_consistency(),
        score_volatility(),
        score_coverage()
    ],
    'Weight': [0.3, 0.2, 0.3, 0.2]
})

overall_score = (quality_scorecard['Score'] * quality_scorecard['Weight']).sum()

print("\nQuality Scorecard:")
print(quality_scorecard.to_string(index=False))

print(f"\nOverall Data Quality Score: {overall_score:.1f}/100")

if overall_score >= 85:
    grade = "Excellent"
elif overall_score >= 70:
    grade = "Good"
elif overall_score >= 60:
    grade = "Moderate"
else:
    grade = "Needs Improvement"

print(f"Grade: {grade}")

# ============================================================================
# PART 3C: RECOMMENDATIONS
# ============================================================================

print("\n" + "="*80)
print("PART 3C: RECOMMENDATIONS FOR PHASE 4")
print("="*80)

print("\n1. MODELING APPROACH:")
print("   ✓ Recommended: Multi-resolution Ensemble")
print("   ✓ Prophet for trend & seasonality baseline")
print("   ✓ XGBoost for feature-rich predictions")
print("   ✓ LightGBM as alternative baseline")

print("\n2. FEATURE ENGINEERING PRIORITY:")
print("   Must-have:")
print("   - Temporal: month, quarter, year, day_of_week")
print("   - Lags: lag_1, lag_7, lag_30, lag_365")
print("   - Rolling: rolling_mean_7, rolling_mean_30")
print("   - Flags: ValidDay, is_special_sunday, DayType")
print("   - Region (categorical)")

print("\n3. SPECIAL CONSIDERATIONS:")
if product_stats['CV'].mean() > 2:
    print(f"   ⚠️ High volatility (avg CV={product_stats['CV'].mean():.2f}) - use robust methods")

if overall_score < 70:
    print(f"   ⚠️ Data quality score {overall_score:.1f} - address issues first")

poor_forecastable = (product_stats['Forecastability_Score'] < 50).sum()
if poor_forecastable > 10:
    print(f"   ⚠️ {poor_forecastable} products with low forecastability - consider grouping")

print("\n4. VALIDATION STRATEGY:")
print("   Training:   2023-01 to 2024-12 (24 months)")
print("   Validation: 2025-01 to 2025-03 (3 months)")
print("   Test:       2025-04 to 2025-06 (3 months)")

print("\n5. TARGET METRICS:")
print("   Daily:   MAPE < 20-30% (due to high volatility)")
print("   Weekly:  MAPE < 25-35%")
print("   Monthly: MAPE < 30-40%")

print("\n6. NEXT STEPS:")
print("   ✓ Proceed with Phase 4: Forecasting Implementation")
print("   ✓ Start with baseline models (Prophet, XGBoost)")
print("   ✓ Iterate based on validation results")
print("   ✓ Build ensemble for production")

# Save results
product_stats.to_csv(r"/home/duykhongngu28/massive/unis_demand_forecast/data/F_Bo/processed/forecastability_scores.csv", index=False)
quality_scorecard.to_csv(r"/home/duykhongngu28/massive/unis_demand_forecast/data/F_Bo/processed/data_quality_scorecard.csv", index=False)

print("\n✓ Saved: forecastability_scores.csv")
print("✓ Saved: data_quality_scorecard.csv")

print("\n" + "="*80)
print("✅ PHASE 3 ASSESSMENT COMPLETE")
print("="*80)
print("\nAll assessments completed successfully!")
print("Ready for Phase 4: Forecasting Implementation")

