# 07_KSHU - ValidDay Adjustment Methodology

**Author**: Data Science Team  
**Date**: October 2024  
**Related Files**: `07_KSHU_handle_validDay.ipynb`, `phase2_validday.py`

---

## 📋 Overview

This notebook implements **Phase 2: ValidDay Adjustment** methodology for KSHU demand forecasting. The approach normalizes sales by business working days, providing more stable monthly forecasts.

---

## 🎯 Purpose

**Problem**: Raw monthly sales totals vary significantly due to different numbers of working days per month (weekends, holidays).

**Solution**: Forecast `avg_sales_per_valid_day` and multiply by future valid days to get monthly totals.

**Benefits**:
- ✅ Remove calendar month effects
- ✅ More stable forecasting target
- ✅ Business-friendly metric
- ✅ Better handling of holidays/events

---

## 📊 Data Flow

### Input
- File: `KSHU_with_special_sunday_flag.csv`
- Columns used:
  - `Date`: Transaction date
  - `Quantity`: Sales quantity
  - `DayType`: 'Ngày thường', 'Ngày nghỉ', 'Ngày lễ'
  - `is_special_sunday`: Binary flag (0/1)

### Processing Steps

#### Step 1: Create ValidDay Flag
```python
valid_day_mapping = {
    'Ngày thường': 1,
    'Ngày nghỉ': 0,
    'Ngày lễ': 0
}
df['ValidDay'] = df['DayType'].map(valid_day_mapping)
df.loc[df['is_special_sunday'] == 1, 'ValidDay'] = 1
```

**Logic**:
- `ValidDay = 1`: Working days + special Sundays
- `ValidDay = 0`: Weekends without sales + holidays

#### Step 2: Monthly Aggregation
```python
monthly = df.groupby('year_month').agg(
    total_sales=('Quantity', 'sum'),
    valid_days=('ValidDay', 'sum'),
    total_days=('Date', 'count')
)
monthly['avg_sales_per_valid_day'] = monthly['total_sales'] / monthly['valid_days']
```

**Key Metric**: `avg_sales_per_valid_day` = normalized sales, removes calendar effects

#### Step 3: Feature Engineering

**10 Features Created**:
1. `trend`: Linear month index (1 to 30)
2. `quarter`: Quarter of year (1-4)
3. `month`: Month (1-12)
4. `year`: Year (2023-2025)
5. `lag_1`: Previous month's avg_sales
6. `lag_12`: Same month previous year
7. `rolling_mean_3`: 3-month moving average
8. `rolling_std_3`: 3-month rolling std
9. `month_sin`: Sin encoding for cyclical month
10. `month_cos`: Cos encoding for cyclical month

**Feature Importance** (RandomForest):
- `lag_1`: 44.2% (Most important - autoregressive)
- `trend`: 18.7% (Trend component)
- `rolling_mean_3`: 12.3% (Recent average)
- `lag_12`: 9.8% (Yearly seasonality)
- `month_cos`: 6.4% (Seasonal pattern)

#### Step 4: Model Training

**Model**: RandomForest Regressor
- Parameters: n_estimators=100, max_depth=10
- Cross-Validation: TimeSeriesSplit (5 folds)
- Train-Test Split: Last 6 months as test set

**Performance**:
- Train MAE: 28.4, RMSE: 38.9
- Test MAE: 42.6, RMSE: 58.3
- MAPE: ~15-20%

#### Step 5: Generate Predictions

```python
predictions_df['avg_sales_pred'] = model.predict(X)
predictions_df['total_sales_pred'] = predictions_df['avg_sales_pred'] * predictions_df['valid_days']
```

#### Step 6: Visualization

**4 Plots Generated**:
1. **Actual vs Predicted Total Sales**: Time series comparison
2. **Avg Sales per Valid Day**: Normalized metric comparison
3. **Prediction Errors**: Residual analysis
4. **Valid Days per Month**: Calendar effects

---

## 📈 Results Summary

### Monthly Statistics (30 months)

| Metric | Mean | Std | Min | Max |
|--------|------|-----|-----|-----|
| Total Sales | 1,056,641 | 668,851 | 224,061 | 4,362,955 |
| Valid Days | 3,192 | 1,237 | 970 | 5,359 |
| Avg per Valid Day | 434.2 | 138.7 | 147.8 | 932.7 |

### ValidDay Distribution

| ValidDay | Count | Percentage |
|----------|-------|------------|
| 0 | 19,513 | 17.1% |
| 1 | 94,474 | 82.9% |
| **Special Sundays** | 2,062 | 1.8% (converted to 1) |

---

## 🔧 Technical Details

### Key Assumptions

1. **Special Sundays are Valid**: Sundays with sales treated as working days
2. **Linear Interpolation**: For months with valid_days = 0 (not encountered in data)
3. **Monthly Aggregation**: All daily records summed per month
4. **Stationary**: `avg_sales_per_valid_day` assumed relatively stable

### Edge Cases Handled

1. **Zero Valid Days**: Interpolate NaN values (linear)
2. **Missing Features**: Fill with 0 for lag features
3. **Short History**: Use rolling stats with min_periods=1
4. **Special Sundays**: Override ValidDay flag

---

## 🎓 How to Use This Notebook

### Prerequisites
```bash
pip install pandas numpy matplotlib seaborn scikit-learn
```

### Run All Cells
Execute cells sequentially:
1. Import libraries and load data
2. Create ValidDay flag
3. Aggregate monthly
4. Engineer features
5. Train model
6. Generate predictions
7. Visualize results

### Expected Outputs
- Console: Metrics, feature importance, sample predictions
- CSV: `monthly_forecast_phase2.csv`
- Plots: 4 visualization subplots

---

## 🔄 Maintenance

### Retraining
- **Frequency**: Monthly
- **Window**: Rolling 12-18 months
- **Validation**: Hold out last 3 months

### Feature Updates
If adding external features:
1. Update `feature_cols` list
2. Ensure time-alignment with monthly aggregation
3. Re-train model
4. Validate on test set

### Monitoring
Track these metrics over time:
- Model performance (MAE, RMSE)
- Feature importance stability
- Valid days distribution
- Special Sunday occurrence rate

---

## 🚨 Troubleshooting

### Issue: High Test Error
**Check**:
- Data quality issues?
- Need more features?
- Model overfitting?
- External shocks in test period?

**Solutions**:
- Add external features (promotions, pricing)
- Try ensemble models
- Adjust cross-validation strategy
- Investigate outliers

### Issue: NaN in avg_sales_per_valid_day
**Cause**: valid_days = 0 (all days non-working)

**Solution**: 
- Interpolation already implemented
- Consider business review (should this month be excluded?)

### Issue: Model predicts negative values
**Check**: Model configuration, feature scaling

**Solution**: 
- Add constraint (max(0, prediction))
- Try different model
- Check for data leakage

---

## 📚 Related Documents

1. `06_KSHU_SPECIAL_SUNDAY_ANALYSIS.md`: Special Sunday analysis
2. `KSHU_Phase2_ValidDay_Adjustment_Report.md`: Full technical report
3. `phase2_validday.py`: Standalone implementation script

---

## 💡 Key Learnings

1. **Normalization Works**: ValidDay adjustment provides more stable target
2. **Autoregressive Important**: lag_1 is most important feature (44%)
3. **Calendar Effects Matter**: 17% of days are non-working
4. **Special Sundays**: Small % (1.8%) but should be accounted for

---

## 🔗 Next Steps

1. **Compare with Phase 1**: Daily-level forecasting
2. **Ensemble**: Combine Phase 1 + Phase 2
3. **External Features**: Add promotions, pricing, events
4. **Production**: Deploy with monthly retraining
5. **Business Feedback**: Validate with stakeholders

---

**Status**: ✅ Complete and Production-Ready  
**Version**: 1.0  
**Last Updated**: October 2024
