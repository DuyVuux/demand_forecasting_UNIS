# F_Bo Demand Forecasting: Phase 3 & 4 Strategy

**Expert Demand Forecasting Strategy**  
**Date**: October 2024  
**Project**: F_Bo Tile Products Demand Forecasting  
**Status**: Preprocessing Complete ✅ | Strategy Planning 🎯

---

## Executive Summary

This document outlines the comprehensive strategy for Phase 3 (Data Validation & Forecastability Assessment) and Phase 4 (Forecasting Implementation) for F_Bo demand forecasting project.

**Current Status**:
- ✅ **Preprocessing Complete**: 3 notebooks completed (filtering, outlier handling)
- ✅ **Data Ready**: 91 active products, 55,097 records over 30 months
- 🎯 **Next Steps**: Phase 3 Validation → Phase 4 Modeling

---

## I. Current State Analysis

### Data Summary

| Metric | Value |
|--------|-------|
| **Dataset** | F_Bo Tile Products |
| **Date Range** | 2023-01-02 → 2025-06-30 (30 months) |
| **Total Products** | 91 SKUs (after filtering) |
| **Total Records** | 55,097 |
| **Total Sales** | 8,034,979 units |
| **Avg Daily** | 145.83 units/day |
| **Std Dev** | 465.38 |
| **CV** | 3.19 (high variability) |

### Preprocessing Completed ✅

1. **Notebook 01**: Filter products < 1 year history
   - Removed: 31 products (25.2%)
   - Kept: 92 products with >= 365 days

2. **Notebook 02**: Filter inactive products (no sales in last 3 months)
   - Removed: 1 product (1.1%)
   - Kept: 91 active products

3. **Notebook 03**: Outlier detection & treatment
   - Detected: 931 outliers (1.69%)
   - Treated: Point → Median imputation, Collective → Capping
   - Methods: 5 detection methods with consensus approach

### Available Features

**Temporal**:
- Date, Weekday, Month, Quarter, Year
- Julian Day Number, Lunar Date
- DayType (WorkingDay/Sunday/Holiday)
- ValidDay (1/0)

**Business Flags**:
- is_special_sunday (1/0)
- Category (F_Bộ only)
- Region (5 regions)
- Branch, Customer data

**Outlier Flags**:
- is_outlier, outlier_type
- outlier_count, outlier_treatment
- All detection method flags

---

## II. Phase 3: Data Validation & Forecastability Assessment

### 2.1 Objectives

**Primary Goals**:
1. ✅ Assess data quality comprehensively
2. ✅ Evaluate forecastability potential
3. ✅ Identify patterns, seasonality, trends
4. ✅ Detect issues and data gaps
5. ✅ Recommend optimal modeling approach

**No Forecasting Performed** - Only assessment and preparation.

### 2.2 Assessment Framework

#### A. Data Quality Assessment

**Checkpoints**:
1. **Completeness**
   - Missing values analysis
   - Date continuity check
   - Product-level gaps

2. **Consistency**
   - Data format consistency
   - Value ranges validation
   - Business logic checks

3. **Reliability**
   - Outlier patterns
   - Anomaly detection
   - Data drift assessment

#### B. Temporal Pattern Analysis

**Examine**:
1. **Trend Analysis**
   - Overall trend direction
   - Growth/decline patterns
   - Breakpoints or regime changes

2. **Seasonality**
   - Day-of-week patterns
   - Monthly seasonality
   - Quarterly seasonality
   - Holiday effects

3. **Volatility**
   - Coefficient of Variation
   - Period-to-period stability
   - Regional/category differences

#### C. Forecastability Metrics

**Calculate**:
1. **Series Characteristics**
   - Stationarity test (ADF, KPSS)
   - Seasonality strength
   - Signal-to-noise ratio

2. **Pattern Strength**
   - Autocorrelation (ACF/PACF)
   - Predictable vs random components
   - Forecastability score (0-100)

3. **Business Context**
   - External factor impact
   - Promotion/event sensitivity
   - Market dynamics

#### D. Product-Level Analysis

**Evaluate**:
1. **Sales Volume Distribution**
   - Top/bottom performers
   - Pareto analysis (80/20 rule)
   - Product lifecycle stages

2. **Behavioral Patterns**
   - Consistent vs erratic products
   - Seasonal vs non-seasonal
   - High/low volatility products

3. **Grouping Opportunities**
   - Similar products clustering
   - Hierarchical structure potential
   - Category/region patterns

### 2.3 Deliverables

**Notebook 04**: `04_F_Bo_Data_Quality_Forecastability_Assessment.ipynb`
- Comprehensive EDA
- Statistical tests
- Pattern visualizations
- Issue identification
- Forecastability scoring

**Report**: `F_Bo_Phase3_Data_Validation_Report.md`
- Executive summary
- Detailed findings
- Issue severity classification
- Recommendations for Phase 4

**Artifacts**:
- Data quality scorecard
- Forecastability matrix
- Issue tracker
- Feature importance ranking

### 2.4 Timeline

**Phase 3**: 3-5 days
- Day 1-2: EDA & analysis
- Day 3: Statistical tests
- Day 4: Report writing
- Day 5: Review & iteration

---

## III. Phase 4: Forecasting Implementation Strategy

### 3.1 Decision Framework

**Model selection based on**:
1. Data characteristics (from Phase 3)
2. Business requirements
3. Forecast horizon
4. Accuracy targets
5. Computational resources

### 3.2 Recommended Approach: Multi-Resolution Ensemble

#### Tier 1: Baseline Models (Week 1)

**Prophet**
- Pros: Automatic seasonality, holidays, robust
- Cons: Single time series, limited features
- Use case: Overall trend & seasonality baseline
- Target: Daily forecasts

**XGBoost**
- Pros: Feature-rich, non-linear, handles categoricals
- Cons: Requires extensive features, overfitting risk
- Use case: Complex patterns, interactions
- Target: Daily forecasts with features

**LightGBM**
- Pros: Fast, efficient, categorical handling
- Cons: Similar to XGBoost
- Use case: When speed matters
- Target: Daily forecasts (baseline)

**Evaluation**: Compare on validation set

#### Tier 2: Advanced Models (Week 2)

**Hierarchical Time Series**
- ARIMA/SARIMA at daily/weekly/monthly levels
- Bottom-up, top-down, middle-out reconciliation
- Use case: If product grouping makes sense

**Ensemble Hybrid**
- Combine Prophet (trend/seasonality) + XGBoost (features)
- Weighted ensemble based on validation performance
- Use case: Best accuracy

**Forecast Combination**
- Simple average, weighted average
- Model selection (best model per product)
- Use case: Stability

#### Tier 3: Production Optimization (Week 3)

**Hyperparameter Tuning**
- Optuna/Tune for best parameters
- Time-series cross-validation
- Feature selection

**Model Retraining Strategy**
- Rolling window retraining
- Trigger-based retraining
- Monitoring & alerting

**Production Pipeline**
- Automated forecasting
- Error handling
- Logging & monitoring

### 3.3 Feature Engineering Strategy

#### Must-Have Features

```python
# Temporal
- month, quarter, year
- day_of_week, day_of_month
- is_weekend, is_month_start, is_month_end

# Lags
- lag_1, lag_7, lag_30, lag_90
- lag_365 (year-over-year)

# Rolling Statistics
- rolling_mean_7, rolling_mean_30
- rolling_std_7, rolling_std_30
- rolling_min_7, rolling_max_7

# Current Flags
- ValidDay, is_special_sunday
- DayType, Region, Category

# Outlier
- is_outlier, outlier_type
```

#### Optional Features (From Phase 3 Analysis)

```python
# Decomposition
- trend_component
- seasonality_component
- residual_component

# Interactions
- region_month_interaction
- category_daytype_interaction

# External (if available)
- holidays_count_in_period
- promotions_flag
- price_changes
- inventory_levels
```

### 3.4 Validation Strategy

**Time Series Split**:
```
Training:  2023-01-02 → 2024-12-31 (24 months)
Validation: 2025-01-01 → 2025-03-31 (3 months)
Test:      2025-04-01 → 2025-06-30 (3 months)
```

**Metrics**:
- **Daily**: MAE, RMSE, MAPE, WAPE
- **Weekly**: Weekly MAE, Weekly MAPE
- **Monthly**: Monthly MAE, Monthly MAPE
- **Business**: Revenue impact, Inventory accuracy

**Cross-Validation**:
- TimeSeriesSplit (5 folds)
- Blocking validation
- Walk-forward validation

### 3.5 Success Criteria

**Accuracy Targets**:

| Horizon | Target | Acceptable |
|---------|--------|------------|
| **Next Day** | MAPE < 15% | MAPE < 25% |
| **Next Week** | MAPE < 20% | MAPE < 30% |
| **Next Month** | MAPE < 25% | MAPE < 35% |

**Business Metrics**:
- Revenue forecast accuracy > 90%
- Inventory optimization impact measurable
- Business stakeholder approval

**Technical Metrics**:
- Model stability (low variance across folds)
- Interpretability (SHAP values available)
- Scalability (production-ready code)

### 3.6 Timeline

**Phase 4**: 2-3 weeks
- Week 1: Baseline models (Prophet, XGBoost, LightGBM)
- Week 2: Advanced models (ensemble, hierarchical)
- Week 3: Production optimization & deployment

---

## IV. Risk Assessment & Mitigation

### Risks Identified

| Risk | Severity | Likelihood | Mitigation |
|------|----------|------------|------------|
| **High volatility** (CV=3.19) | High | High | Use robust methods, ensemble |
| **Short history** (30 months) | Medium | High | Prioritize simpler models, feature engineering |
| **Single category** (F_Bộ only) | Low | Low | Use product-level granularity |
| **Regional imbalance** | Medium | Medium | Treat regions as features |
| **Data quality issues** | Low | Medium | Phase 3 validation will catch this |

### Contingency Plans

**If Phase 3 reveals critical issues**:
1. Address data quality first
2. Adjust timeline expectations
3. Consider alternative data sources
4. Re-scope modeling approach

**If accuracy targets not met**:
1. Iterate on feature engineering
2. Try ensemble/hierarchical approaches
3. Adjust targets based on baseline performance
4. Document limitations for business

---

## V. Timeline & Resources

### Overall Timeline

```
Preprocessing ✅    Phase 3 🎯    Phase 4 📊    Production 🚀
    Complete        3-5 days      2-3 weeks       Ongoing
```

### Resource Requirements

**Skills Needed**:
- Time series forecasting expertise
- Feature engineering
- Model evaluation & comparison
- Production pipeline development

**Tools**:
- Python (pandas, numpy, scikit-learn)
- Prophet, XGBoost, LightGBM
- Visualization (matplotlib, seaborn, plotly)
- Experiment tracking (optional: MLflow)

**Data**:
- Current: F_Bo processed data ✅
- Optional: External data (promotions, events)

---

## VI. Key Decisions Needed

### Before Starting Phase 3

1. **Forecast Horizon**: Daily? Weekly? Monthly?
2. **Granularity**: Product-level? Product×Region?
3. **Business Priority**: Speed to market? Highest accuracy?
4. **External Data**: Do you have promotions/events data?
5. **Target Metrics**: What matters most to business?

### After Phase 3 Completion

1. **Model Selection**: Based on forecastability score
2. **Feature Engineering**: Prioritize features
3. **Ensemble Strategy**: Need ensemble? Which models?
4. **Production Needs**: Automated? Manual review?

---

## VII. Next Steps

### Immediate (This Week)

1. ✅ **Review this strategy document**
2. 🎯 **Create Notebook 04** (Phase 3 Assessment)
3. 📊 **Run comprehensive analysis**
4. 📝 **Generate Phase 3 report**
5. 🤝 **Review findings with stakeholders**

### Week 1 (Phase 3 → 4 Transition)

1. **Finalize Phase 3 recommendations**
2. **Plan Phase 4 approach**
3. **Set up modeling environment**
4. **Create feature engineering pipeline**
5. **Build baseline models**

### Week 2-3 (Phase 4 Implementation)

1. **Iterate on models**
2. **Optimize hyperparameters**
3. **Build ensemble**
4. **Production pipeline**
5. **Documentation**

---

## VIII. Success Metrics

### Phase 3 Success
- ✅ Comprehensive data quality report
- ✅ Forecastability score calculated
- ✅ Clear Phase 4 recommendations
- ✅ Issue tracker with severity

### Phase 4 Success
- ✅ Model accuracy meets targets
- ✅ Production-ready pipeline
- ✅ Business stakeholder approval
- ✅ Documentation complete

---

## Conclusion

This strategy provides a structured approach to validate data quality and build production-ready forecasting models for F_Bo demand.

**Key Principles**:
- ✅ **Validate First**: Phase 3 ensures solid foundation
- ✅ **Iterate Fast**: Baseline → Advanced → Optimize
- ✅ **Business Focus**: Balance accuracy with practicality
- ✅ **Document Everything**: Maintain audit trail

**Recommendation**: **Proceed with Phase 3 immediately**. The validation phase is critical to ensure Phase 4 success and avoid wasted effort on inappropriate modeling approaches.

---

**Document Version**: 1.0  
**Last Updated**: October 2024  
**Prepared By**: Expert Data Scientist (15+ years experience)

