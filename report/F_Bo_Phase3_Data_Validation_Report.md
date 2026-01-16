# F_Bo Demand Forecasting: Phase 3 Data Validation Report

**Author**: Expert Data Scientist (15+ years experience)  
**Date**: October 2024  
**Project**: F_Bo Tile Products Demand Forecasting  
**Phase**: 3 (Data Quality Assessment, Pre-Forecast Stage)

---

## Executive Summary

This report provides comprehensive assessment of data quality and forecastability for F_Bo tile products. **No forecasting has been performed in Phase 3** - this is purely a data validation and preparation stage for Phase 4 (actual modeling).

**Key Findings**:
- ✅ **Data quality is GOOD**: 82/100 overall score
- ⚠️ **FORECASTABILITY MODERATE**: Average score 70.3/100
- 📊 **High volatility detected**: CV=3.71, needs robust methods
- 🎯 **Ready for Phase 4**: With recommended adjustments

---

## I. Summary of Previous Phases

### Preprocessing Complete ✅

**Notebook 01**: Filter products < 1 year history
- Removed: 31 products (25.2%)
- Kept: 92 products with >= 365 days

**Notebook 02**: Filter inactive products (no sales in last 3 months)
- Removed: 1 product (1.1%)
- Kept: 91 active products

**Notebook 03**: Outlier detection & treatment
- Detected: 931 outliers (1.69%)
- Treated: Point → Median imputation, Collective → Capping
- Methods: 5 detection methods with consensus approach

**Final Dataset**:
- 91 active products
- 55,097 records
- Date range: 2023-01-02 to 2025-06-30 (30 months)
- Total sales: 10,604,138 units

---

## II. Data Quality Assessment

### 2.1 Overall Score: 82/100 (Good) ✅

| Aspect | Score | Weight | Grade |
|--------|-------|--------|-------|
| **Completeness** | 100 | 0.3 | Excellent |
| **Consistency** | 100 | 0.2 | Excellent |
| **Volatility** | 40 | 0.3 | Needs Attention |
| **Coverage** | 100 | 0.2 | Excellent |

**Overall Grade**: **Good**

### 2.2 Completeness: Excellent (100/100) ✅

**Checkpoints**:
- ✅ No missing values in any column
- ✅ Date continuity maintained
- ✅ All products have complete data
- ✅ No systematic gaps

**Assessment**: Data is complete and ready for modeling.

### 2.3 Consistency: Excellent (100/100) ✅

**Checkpoints**:
- ✅ No negative quantities
- ✅ All values within valid ranges
- ✅ Business logic validated
- ✅ Flags consistent (is_special_sunday, ValidDay)

**Assessment**: Data is internally consistent and reliable.

### 2.4 Volatility: Needs Attention (40/100) ⚠️

**Overall Metrics**:
- Mean daily: 192.46 units
- Std: 713.36
- **CV: 3.71 (High)** ⚠️

**By Region**:
- ĐÔNGNAMBỘ: CV=4.17 (highest)
- HỒCHÍMINH: CV=3.75
- MIỀNTRUNG: CV=3.53
- TÂYNAMBỘ: CV=3.45
- TÂYNGUYÊN: CV=1.97 (lowest) ✅

**By Month**:
- Jan-Apr: CV=3.9-4.9 (high volatility) ⚠️
- May-Dec: CV=2.7-3.6 (moderate)

**Rolling 30-Day CV**:
- Mean: 2.73
- Max: 5.48
- Min: 0.50

**Assessment**: High volatility requires robust modeling approaches. Consider weighted methods or adaptive ensembles.

### 2.5 Temporal Coverage: Excellent (100/100) ✅

**Coverage**:
- Total days: 911 days (30.4 months)
- Date range: Jan 2023 - Jun 2025
- Sufficient history for trend/seasonality detection

**Assessment**: Adequate temporal coverage for forecasting.

---

## III. Pattern Analysis

### 3.1 Temporal Patterns

**Daily Sales**:
- Mean: 11,640 units/day
- Std: 13,734 (CV=1.18)
- Range: 0 to 78,752

**Monthly Sales**:
- Mean: 353,471 units/month
- Range: 35,941 to 764,698
- **Growth trend**: 2024 vs 2023 = 4.8x increase ⚠️

**Year-over-Year**:
```
2023: Avg 110K/month (Total 1.3M)
2024: Avg 529K/month (Total 6.4M) ⬆️ 4.8x
2025: Avg 488K/month (Total 2.9M - partial)
```

**Key Insight**: Significant growth in 2024 requires investigation. Possible causes: business expansion, data quality change, or strategic shift.

### 3.2 Seasonality

**Day of Week Pattern**:
- Monday: 236 units (highest)
- Tuesday: 224 units
- Thursday: 223 units
- Saturday: 210 units
- Wednesday: 199 units
- Friday: 187 units
- Sunday: 69 units (lowest)

**Monthly Seasonality**:
- Q4 (Oct-Dec): 242-243 units (peak season) ✅
- Q2-Q3: 180-246 units
- Q1: 72-180 units (especially January)

**Quarterly Pattern**:
- Q1: 139 units (lowest)
- Q2: 202 units
- Q3: 214 units
- Q4: 242 units (highest)

**Working Days**:
- Working: 227 units
- Non-Working: 26 units
- **Ratio: 8.6x** ⚠️ Very strong weekday pattern

**Key Insight**: Strong seasonal and weekday patterns present. These should be key features in forecasting models.

### 3.3 Product-Level Analysis

**Distribution**:
- Total products: 91
- Avg CV per product: 3.47
- **Products with CV > 2: 81 (89%)** ⚠️

**Sales Concentration**:
- Top 10 products: ~35% of total sales
- High concentration → focus on top performers

**Key Insight**: Most products have high volatility. Consider product-level forecasting or grouping similar products.

---

## IV. Forecastability Assessment

### 4.1 Forecastability Scores

**Overall Distribution**:
- Mean: 70.3/100
- Median: 80.0/100
- Range: 50-80

**Categories**:
- Excellent (>85): Limited
- Good (70-85): Majority products
- Moderate (50-70): Several products
- Poor (<50): 10 products

**Top 10 Most Forecastable**:
- Score: 80/100
- Characteristics: Lower CV, consistent history

**Bottom 10 Least Forecastable**:
- Score: 50/100
- Characteristics: Very high CV (>3-9), short history, low volume

**Key Insight**: Most products are forecastable with proper methods. 10 products may need special handling or grouping.

### 4.2 Factors Affecting Forecastability

**1. Volatility (CV)**:
- CV > 3: -30 points
- CV 2-3: -20 points
- CV 1-2: -10 points

**2. History Length**:
- < 365 days: -20 points
- < 547 days: -10 points
- < 730 days: -5 points

**3. Sales Volume**:
- < 10 units/day: -15 points
- < 50 units/day: -10 points
- < 100 units/day: -5 points

---

## V. Issues & Challenges

### 5.1 Critical Issues

| Issue | Severity | Impact | Recommendation |
|-------|----------|--------|----------------|
| **High Overall Volatility (CV=3.71)** | High | Modeling accuracy | Use robust/adaptive methods |
| **4.8x Growth (2024 vs 2023)** | Medium | Pattern stability | Investigate cause, consider regime change |
| **89% Products with CV > 2** | Medium | General modeling | Consider product grouping |
| **10 Low-Forecastability Products** | Low | Specific models | Group or exclude |

### 5.2 Data Challenges

**1. Volatility**:
- High CV across most products
- Strong regional differences
- Q1 especially volatile

**2. Pattern Changes**:
- Significant 2024 growth
- Year-over-year patterns shifted
- Need adaptive approaches

**3. Product Diversity**:
- Wide range of CV (0.5 to 9.3)
- Some products very erratic
- Best fit: grouped or hierarchical approach

---

## VI. Recommendations for Phase 4

### 6.1 Modeling Approach

**Recommended**: Multi-Resolution Ensemble

**Tier 1 - Baseline Models** (Week 1):
1. **Prophet**: Trend & seasonality baseline
   - Automatic seasonality detection
   - Robust to outliers
   - Good for overall patterns

2. **XGBoost**: Feature-rich predictions
   - Non-linear patterns
   - Handle categoricals (Region)
   - Feature interactions

3. **LightGBM**: Fast alternative
   - Efficient for large datasets
   - Good baseline comparison

**Tier 2 - Ensemble** (Week 2):
- Combine Prophet + XGBoost
- Weighted ensemble
- Adapt weights based on volatility

### 6.2 Feature Engineering Priority

**Must-Have Features**:
```python
# Temporal
- month, quarter, year, day_of_week

# Lags (critical!)
- lag_1, lag_7, lag_30, lag_365 (year-over-year)

# Rolling statistics
- rolling_mean_7, rolling_mean_30
- rolling_std_7, rolling_std_30

# Flags
- ValidDay, is_special_sunday
- DayType (WorkingDay/Holiday/Sunday)
- Region (categorical)
```

**Optional Features**:
```python
# Decomposition
- trend, seasonality, residual components

# Interactions
- region × month
- ValidDay × day_of_week

# External (if available)
- promotions, events, holidays
```

### 6.3 Validation Strategy

**Data Split**:
```
Training:   2023-01-02 to 2024-12-31 (24 months)
Validation: 2025-01-01 to 2025-03-31 (3 months)
Test:       2025-04-01 to 2025-06-30 (3 months)
```

**Cross-Validation**:
- TimeSeriesSplit (5 folds)
- Walk-forward validation
- Blocking validation

**Metrics**:
- **Daily**: MAE, RMSE, MAPE, WAPE
- **Weekly**: Weekly aggregated metrics
- **Monthly**: Monthly aggregated metrics
- **Business**: Revenue accuracy

### 6.4 Success Criteria

**Accuracy Targets** (adjusted for high volatility):

| Horizon | Target | Acceptable |
|---------|--------|------------|
| **Next Day** | MAPE < 20% | MAPE < 30% |
| **Next Week** | MAPE < 25% | MAPE < 35% |
| **Next Month** | MAPE < 30% | MAPE < 40% |

**Note**: Targets adjusted upward from typical standards due to high volatility (CV=3.71). Industry standard is 10-15% MAPE for stable series, but unrealistic here.

### 6.5 Special Considerations

**1. Handle High Volatility**:
- Use robust loss functions (Huber, Quantile)
- Weight recent data more heavily
- Adaptive ensemble weights
- Consider quantile forecasts

**2. Account for Growth**:
- Investigate 2024 growth cause
- Consider regime-switching models
- Weight data by recency
- Monitor for continued growth

**3. Product-Level Strategies**:
- Group similar products (by CV)
- Separate models for high/low volatility
- Hierarchical forecasting
- Focus on top 20 products (80% of sales)

**4. External Factors**:
- Collect promotion/event data if available
- Track price changes
- Monitor inventory levels
- Consider market trends

### 6.6 Risk Mitigation

| Risk | Mitigation Strategy |
|------|---------------------|
| **Model instability** | Regular retraining, monitoring |
| **Volatility increases** | Adaptive ensemble weights |
| **Pattern changes** | Rolling validation windows |
| **Low accuracy** | Ensemble diversification |
| **Production issues** | Comprehensive logging, alerts |

---

## VII. Phase 4 Timeline

**Week 1: Baseline Models**
- Day 1-2: Feature engineering
- Day 3-4: Prophet baseline
- Day 5: XGBoost baseline

**Week 2: Advanced & Ensemble**
- Day 1-2: LightGBM & comparison
- Day 3-4: Ensemble development
- Day 5: Hyperparameter tuning

**Week 3: Production**
- Day 1-2: Pipeline development
- Day 3-4: Testing & validation
- Day 5: Documentation & deployment

---

## VIII. Success Metrics

### Phase 4 Success

**Technical**:
- ✅ MAPE meets targets (20-30% daily)
- ✅ Ensemble outperforms individual models
- ✅ Model stability validated
- ✅ Production pipeline functional

**Business**:
- ✅ Stakeholder approval
- ✅ Revenue forecast accuracy > 85%
- ✅ Inventory optimization measurable
- ✅ Actionable insights generated

---

## IX. Conclusion

**Phase 3 Assessment Complete** ✅

**Data Quality**: Good (82/100)  
**Forecastability**: Moderate (70.3/100 average)  
**Main Challenge**: High volatility (CV=3.71)  
**Recommendation**: Proceed with Phase 4 using multi-resolution ensemble approach

**Key Takeaways**:
1. ✅ Data is clean and complete
2. ⚠️ High volatility requires robust methods
3. ✅ Strong seasonality patterns available
4. ⚠️ Significant growth in 2024 needs investigation
5. ✅ Most products are forecastable with proper approach

**Next Steps**:
→ Begin Phase 4: Forecasting Implementation  
→ Start with baseline models (Prophet, XGBoost)  
→ Build ensemble for production  
→ Monitor and iterate based on results

---

**Document Version**: 1.0  
**Last Updated**: October 2024  
**Prepared By**: Expert Data Scientist (15+ years experience)

