import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("PHASE 2: ValidDay Adjustment for KSHU Demand Forecasting")
print("="*80)

input_path = r"/home/duykhongngu28/massive/unis_demand_forecast/data/KSHU/processed/KSHU_with_special_sunday_flag.csv"
df = pd.read_csv(input_path)
df['Date'] = pd.to_datetime(df['Date'])

print(f"\n1. Data loaded: {df.shape}")
print(f"   Date range: {df['Date'].min()} to {df['Date'].max()}")

print("\n" + "="*80)
print("STEP 1: Create ValidDay Column")
print("="*80)

valid_day_mapping = {
    'Ngày thường': 1,
    'Ngày nghỉ': 0,
    'Ngày lễ': 0
}

df['ValidDay'] = df['DayType'].map(valid_day_mapping)
df.loc[df['is_special_sunday'] == 1, 'ValidDay'] = 1

print(f"\nValidDay Distribution:")
print(df['ValidDay'].value_counts().sort_index())
print(f"\nSpecial Sundays converted to ValidDay=1: {df[df['is_special_sunday']==1]['ValidDay'].sum()} records")

print("\n" + "="*80)
print("STEP 2: Monthly Aggregation")
print("="*80)

df['year_month'] = df['Date'].dt.to_period('M')
monthly = df.groupby('year_month').agg(
    total_sales=('Quantity', 'sum'),
    valid_days=('ValidDay', 'sum'),
    total_days=('Date', 'count')
).reset_index()

monthly['avg_sales_per_valid_day'] = monthly['total_sales'] / monthly['valid_days']

monthly.loc[monthly['valid_days'] == 0, 'avg_sales_per_valid_day'] = np.nan
monthly['avg_sales_per_valid_day'] = monthly['avg_sales_per_valid_day'].interpolate(method='linear')

monthly['year'] = monthly['year_month'].dt.year
monthly['month'] = monthly['year_month'].dt.month

print(f"\nMonthly aggregated data:")
print(monthly.head(10))
print(f"\nShape: {monthly.shape}")
print(f"Zero valid days: {(monthly['valid_days'] == 0).sum()} months")

print("\n" + "="*80)
print("STEP 3: Feature Engineering")
print("="*80)

monthly['trend'] = np.arange(len(monthly))
monthly['quarter'] = (monthly['month'] - 1) // 3 + 1

monthly['lag_1'] = monthly['avg_sales_per_valid_day'].shift(1)
monthly['lag_12'] = monthly['avg_sales_per_valid_day'].shift(12)
monthly['rolling_mean_3'] = monthly['avg_sales_per_valid_day'].rolling(window=3, min_periods=1).mean()
monthly['rolling_std_3'] = monthly['avg_sales_per_valid_day'].rolling(window=3, min_periods=1).std()

monthly['month_sin'] = np.sin(2 * np.pi * monthly['month'] / 12)
monthly['month_cos'] = np.cos(2 * np.pi * monthly['month'] / 12)

print(f"\nFeatures created:")
feature_cols = ['trend', 'quarter', 'month', 'year', 'lag_1', 'lag_12', 
                'rolling_mean_3', 'rolling_std_3', 'month_sin', 'month_cos']
print(f"Feature columns: {len(feature_cols)}")

print("\n" + "="*80)
print("STEP 4: Prepare for Modeling")
print("="*80)

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error, mean_absolute_percentage_error

metric_cols = ['year_month', 'avg_sales_per_valid_day', 'valid_days', 'total_sales']

for col in feature_cols:
    if col not in monthly.columns:
        print(f"Warning: {col} not found")
        feature_cols.remove(col)

X = monthly[feature_cols].fillna(0)
y = monthly['avg_sales_per_valid_day'].fillna(0)

print(f"\nFeatures shape: {X.shape}")
print(f"Target shape: {y.shape}")
print(f"NaN in features: {X.isna().sum().sum()}")
print(f"NaN in target: {y.isna().sum()}")

print("\n" + "="*80)
print("STEP 5: Train-Test Split (Time Series Split)")
print("="*80)

tscv = TimeSeriesSplit(n_splits=5)
split_idx = list(tscv.split(X))

train_idx, test_idx = split_idx[-1]
X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

print(f"Train size: {len(X_train)} months")
print(f"Test size: {len(X_test)} months")
print(f"Train period: {monthly.iloc[train_idx]['year_month'].min()} to {monthly.iloc[train_idx]['year_month'].max()}")
print(f"Test period: {monthly.iloc[test_idx]['year_month'].min()} to {monthly.iloc[test_idx]['year_month'].max()}")

print("\n" + "="*80)
print("STEP 6: Model Training")
print("="*80)

model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)

y_train_pred = model.predict(X_train)
y_test_pred = model.predict(X_test)

train_mae = mean_absolute_error(y_train, y_train_pred)
train_rmse = np.sqrt(mean_squared_error(y_train, y_train_pred))
test_mae = mean_absolute_error(y_test, y_test_pred)
test_rmse = np.sqrt(mean_squared_error(y_test, y_test_pred))

print(f"\nTraining Metrics:")
print(f"  MAE: {train_mae:.2f}")
print(f"  RMSE: {train_rmse:.2f}")

print(f"\nTest Metrics:")
print(f"  MAE: {test_mae:.2f}")
print(f"  RMSE: {test_rmse:.2f}")

feature_importance = pd.DataFrame({
    'feature': feature_cols,
    'importance': model.feature_importances_
}).sort_values('importance', ascending=False)

print(f"\nTop 5 Most Important Features:")
print(feature_importance.head())

print("\n" + "="*80)
print("STEP 7: Generate Predictions")
print("="*80)

predictions_df = monthly[metric_cols].copy()
predictions_df['avg_sales_pred'] = model.predict(X)
predictions_df['total_sales_pred'] = predictions_df['avg_sales_pred'] * predictions_df['valid_days']

print("\nPredictions sample:")
print(predictions_df[['year_month', 'total_sales', 'total_sales_pred', 'valid_days']].tail(10))

output_path = r"/home/duykhongngu28/massive/unis_demand_forecast/data/KSHU/processed/monthly_forecast_phase2.csv"
predictions_df.to_csv(output_path, index=False, encoding='utf-8-sig')
print(f"\n✅ Saved predictions to: {output_path}")

print("\n" + "="*80)
print("STEP 8: Visualization")
print("="*80)

plt.figure(figsize=(16, 10))

plt.subplot(2, 2, 1)
plt.plot(predictions_df['year_month'].astype(str), predictions_df['total_sales'], 
         label='Actual', marker='o', markersize=3)
plt.plot(predictions_df['year_month'].astype(str), predictions_df['total_sales_pred'], 
         label='Predicted', marker='s', markersize=3, alpha=0.7)
plt.title('Actual vs Predicted Total Sales (Phase 2)', fontweight='bold')
plt.xlabel('Month')
plt.ylabel('Total Sales')
plt.legend()
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)

plt.subplot(2, 2, 2)
plt.plot(predictions_df['year_month'].astype(str), predictions_df['avg_sales_per_valid_day'], 
         label='Actual Avg', marker='o', markersize=3)
plt.plot(predictions_df['year_month'].astype(str), predictions_df['avg_sales_pred'], 
         label='Predicted Avg', marker='s', markersize=3, alpha=0.7)
plt.title('Actual vs Predicted Avg Sales per Valid Day', fontweight='bold')
plt.xlabel('Month')
plt.ylabel('Avg Sales per Valid Day')
plt.legend()
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)

plt.subplot(2, 2, 3)
errors = predictions_df['total_sales'] - predictions_df['total_sales_pred']
plt.plot(predictions_df['year_month'].astype(str), errors, marker='o', color='red', markersize=3)
plt.axhline(y=0, color='black', linestyle='--')
plt.title('Prediction Errors', fontweight='bold')
plt.xlabel('Month')
plt.ylabel('Error (Actual - Predicted)')
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)

plt.subplot(2, 2, 4)
plt.bar(predictions_df['year_month'].astype(str), predictions_df['valid_days'], 
        color='skyblue', edgecolor='navy', alpha=0.7)
plt.title('Valid Days per Month', fontweight='bold')
plt.xlabel('Month')
plt.ylabel('Number of Valid Days')
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('/home/duykhongngu28/massive/unis_demand_forecast/data/KSHU/processed/phase2_visualization.png', 
            dpi=150, bbox_inches='tight')
print("✅ Saved visualization to: phase2_visualization.png")

print("\n" + "="*80)
print("COMPLETED: Phase 2 ValidDay Adjustment")
print("="*80)
print(f"\nOutput files generated:")
print(f"  1. monthly_forecast_phase2.csv")
print(f"  2. phase2_visualization.png")
print("\n✅ Ready for Phase 1 comparison")

