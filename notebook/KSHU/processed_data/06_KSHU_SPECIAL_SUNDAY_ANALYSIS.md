# 06_KSHU - Special Sunday Analysis for Demand Forecasting

**Author**: Data Science Team  
**Date**: 2024  
**Dataset**: KSHU Sales Data (2023-01 to 2025-06)  
**Version**: 1.0

---

## Executive Summary

Phân tích và xử lý hiện tượng Chủ nhật có bán hàng trong dữ liệu KSHU, một vấn đề quan trọng ảnh hưởng đến weekly seasonality pattern của mô hình Demand Forecasting. Kết quả phân tích cho thấy 61.5% số ngày Chủ nhật có giao dịch bán hàng, không thể coi là ngoại lệ mà cần được xử lý như một pattern đặc thù của business.

---

## 1. Problem Statement

### 1.1 Business Context
- Công ty KSHU theo quy định nghỉ bán vào Chủ nhật
- Trong thực tế, có nhiều ngày Chủ nhật vẫn có giao dịch bán hàng
- Mô hình forecasting hiện tại có thể hiểu sai weekly seasonality

### 1.2 Research Questions
1. Có bao nhiêu ngày Chủ nhật có bán hàng và mức độ phổ biến?
2. Các ngày Chủ nhật đặc biệt có pattern riêng không?
3. Cần xử lý như thế nào trong mô hình forecasting?
4. Có nên train model riêng cho Chủ nhật không?

---

## 2. Data Analysis & Findings

### 2.1 Descriptive Statistics

| Metric | Value | Interpretation |
|--------|-------|----------------|
| Total Sundays | 130 days | All Sundays in dataset period |
| Sundays with sales | 80 days (61.5%) | **High frequency** - not an anomaly |
| Special Sunday records | 2,062 (1.81% of total) | Low volume per occurrence |
| Total sales volume | 2,036,476 units | Significant business impact |
| Mean sales per day | 987.62 ± 2,650.57 | High variability (CV = 1.173) |

**Key Finding**: Hơn 50% Chủ nhật có bán hàng → Đây là pattern business, không phải outlier.

### 2.2 Temporal Distribution

#### By Category
| Category | Total Quantity | Avg Quantity | Non-Zero Days |
|----------|----------------|--------------|---------------|
| F_Solo | 988,183 | 439.97 | 616 |
| F_Bộ | 559,097 | 63.99 | 954 |
| F_NonGach | 489,196 | 91.42 | 492 |

#### By Region
| Region | Total Quantity | Avg Quantity | Non-Zero Days |
|--------|----------------|--------------|---------------|
| ĐÔNGNAMBỘ | 1,039,296 | 209.11 | 539 |
| TÂYNAMBỘ | 393,167 | 64.84 | 754 |
| HỒCHÍMINH | 338,141 | 268.15 | 235 |
| MIỀNTRUNG | 192,389 | 70.11 | 349 |
| TÂYNGUYÊN | 73,483 | 56.74 | 185 |

**Key Finding**: Phân bố không đồng đều theo region và category, cần xử lý trong modeling.

### 2.3 Statistical Test

**T-test**: p-value < 0.001  
→ Có sự khác biệt thống kê rõ ràng giữa Chủ nhật đặc biệt và ngày thường

**Coefficient of Variation**: CV = 1.173  
→ Biến động ở mức vừa phải, có thể model hóa

---

## 3. Feature Engineering

### 3.1 Created Feature

```python
Feature: is_special_sunday
Type: Binary (0/1)
Logic: (Weekday == 'Sunday') AND (Quantity > 0)
Distribution:
  - 0: 111,925 records (98.19%)
  - 1: 2,062 records (1.81%)
```

### 3.2 Feature Usage

#### Usage 1: Direct Feature
```python
X['is_special_sunday'] = df['is_special_sunday']
```

#### Usage 2: Interaction Feature
```python
X['sunday_quantity_interaction'] = df['is_special_sunday'] * df['Quantity']
```

#### Usage 3: Time Series Regressor
```python
# For Prophet, ARIMA, etc.
model.add_regressor('is_special_sunday')
```

---

## 4. Modeling Strategy Recommendations

### 4.1 Decision Framework

Với các tiêu chí:
- **Frequency** (80/130 = 61.5%): >50% → Common pattern
- **Variability** (CV = 1.173): <1.5 → Moderate variation
- **Time pattern**: Uniform distribution across months

**Recommendation**: **Two-Stage Model Approach**

### 4.2 Proposed Architecture

#### Stage 1: Binary Classification
**Objective**: Predict if a Sunday will have sales

**Features**:
- Temporal: `month`, `quarter`, `day_of_month`, `is_holiday`
- Historical: `lag_sunday_sales_binary` (previous N Sundays)
- Calendar: `lunar_date_features`, `is_leap_month`
- Business: `category`, `region`

**Models to test**:
- Logistic Regression (baseline)
- XGBoost Classifier
- LightGBM Classifier

**Evaluation**:
- Metric: F1-score (handling class imbalance)
- Threshold: ROC curve analysis

#### Stage 2: Quantity Regression
**Objective**: Predict sales quantity for special Sundays

**Features**:
- All Stage 1 features (except binary target)
- Interaction: `category * region`, `month * category`
- Lag features: `lag_quantity_7d`, `lag_quantity_30d`
- Rolling statistics: `rolling_mean_7d`, `rolling_std_7d`

**Models to test**:
- XGBoost Regressor
- LightGBM Regressor
- Prophet (with special Sunday regressor)
- Ensemble: (XGBoost + LightGBM + Prophet) / 3

**Evaluation**:
- Metrics: MAE, RMSE, MAPE
- Business metric: WAPE (Weighted Absolute Percentage Error)

### 4.3 Alternative: Single Model with Special Treatment

Nếu two-stage quá phức tạp, có thể dùng single model với:

```python
# Feature engineering
X['sunday_indicator'] = df['is_special_sunday'].astype(int)
X['day_of_week'] = df['Date'].dt.dayofweek
X['is_sunday'] = (X['day_of_week'] == 6).astype(int)

# Interaction
X['sunday_pattern'] = X['is_sunday'] * X['sunday_indicator']

# Model
model = XGBRegressor(...)
```

**Advantage**: Simpler, single model  
**Disadvantage**: May miss nuanced patterns

---

## 5. Implementation Guidelines

### 5.1 Data Preparation

```python
# Load processed data
df = pd.read_csv('data/KSHU/processed/KSHU_with_special_sunday_flag.csv')
df['Date'] = pd.to_datetime(df['Date'])

# Feature engineering
df['month'] = df['Date'].dt.month
df['quarter'] = df['Date'].dt.quarter
df['day_of_month'] = df['Date'].dt.day

# Lag features for Sundays
sunday_mask = df['Weekday'] == 'Sunday'
df['lag_sunday_flag'] = df.groupby(['F_SKU', 'Region'])['is_special_sunday'].shift(4)  # lag 4 weeks
```

### 5.2 Train-Test Split Strategy

**Important**: Không random split, phải theo thời gian

```python
from sklearn.model_selection import TimeSeriesSplit

# Use TimeSeriesSplit
tscv = TimeSeriesSplit(n_splits=5)
for train_idx, test_idx in tscv.split(X):
    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
```

**Alternative**: Manual date-based split
```python
cutoff_date = '2024-06-01'
train = df[df['Date'] < cutoff_date]
test = df[df['Date'] >= cutoff_date]
```

### 5.3 Handling Class Imbalance (Stage 1)

```python
from imblearn.over_sampling import SMOTE

# SMOTE for binary classification
smote = SMOTE(sampling_strategy=0.5, random_state=42)
X_resampled, y_resampled = smote.fit_resample(X_train, y_train)

# Or use class_weight in model
model = XGBClassifier(class_weight='balanced')
```

### 5.4 Hyperparameter Tuning

```python
from optuna import create_study

# For classification (Stage 1)
def objective_classifier(trial):
    params = {
        'n_estimators': trial.suggest_int('n_estimators', 100, 500),
        'max_depth': trial.suggest_int('max_depth', 3, 10),
        'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3),
        'subsample': trial.suggest_float('subsample', 0.6, 1.0),
    }
    model = XGBClassifier(**params, random_state=42)
    scores = cross_val_score(model, X, y, cv=TimeSeriesSplit(5), scoring='f1')
    return scores.mean()

study = create_study(direction='maximize')
study.optimize(objective_classifier, n_trials=50)
```

---

## 6. Model Evaluation & Monitoring

### 6.1 Evaluation Metrics

#### Stage 1 (Classification)
- **Primary**: F1-score
- **Secondary**: Precision, Recall, AUC-ROC
- **Business**: Cost of false positives vs false negatives

#### Stage 2 (Regression)
- **Primary**: WAPE (Weighted Absolute Percentage Error)
- **Secondary**: MAE, RMSE, MAPE
- **Percentile**: P50, P95 error distribution

```python
def calculate_wape(y_true, y_pred):
    return np.abs(y_pred - y_true).sum() / y_true.sum() * 100
```

### 6.2 Model Interpretation

```python
import shap

# Explain model predictions
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_test)
shap.summary_plot(shap_values, X_test)
```

**Key Questions**:
- Is `is_special_sunday` feature important?
- Which categories/regions have strong special Sunday patterns?
- Are temporal features (month, quarter) significant?

### 6.3 Production Considerations

1. **Retraining Schedule**: 
   - Monthly retraining recommended
   - Monitor drift in Sunday sales patterns

2. **Feature Monitoring**:
   - Alert if `is_special_sunday` rate changes >20% month-over-month
   - Track feature importance stability

3. **Business Validation**:
   - Regular review with business team
   - Validate predictions against actual policies

---

## 7. Limitations & Future Work

### 7.1 Current Limitations
1. Limited historical data (2.5 years)
2. No external features (weather, economic indicators)
3. Potential data quality issues in early records
4. Regional policies may vary over time

### 7.2 Future Enhancements
1. **External Data Integration**:
   - Holiday calendar (official + regional)
   - Weather data (impact on logistics)
   - Economic indicators

2. **Advanced Models**:
   - Deep learning (LSTM/Transformer) for sequence modeling
   - Bayesian approaches for uncertainty quantification
   - Causal models (understand business drivers)

3. **Hierarchical Forecasting**:
   - Forecast at SKU level
   - Aggregate to category/region
   - Reconcile for consistency

---

## 8. Code Repository Structure

```
notebook/KSHU/processed_data/
├── 06_KSHU_flaging_special_sunday.ipynb  # Analysis notebook
├── 06_KSHU_SPECIAL_SUNDAY_ANALYSIS.md    # This document
└── 06_README.md                          # Quick reference

tests/
└── test_sunday_flag.py                   # Unit tests (9 test cases)

data/KSHU/processed/
├── KSHU_final.csv                        # Input data
└── KSHU_with_special_sunday_flag.csv    # Output with flag
```

---

## 9. References

1. Hyndman, R.J., & Athanasopoulos, G. (2021). *Forecasting: principles and practice* (3rd ed.)
2. Feature Engineering for Time Series: [Best Practices](https://www.analyticsvidhya.com/blog/2021/04/feature-engineering-techniques-for-time-series-data/)
3. Two-Stage Forecasting: [AutoML Approach](https://www.researchgate.net/publication/335141678_Two-stage_forecasting_approach)

---

## Appendix: Quick Start

### Load data with flag
```python
import pandas as pd

df = pd.read_csv('data/KSHU/processed/KSHU_with_special_sunday_flag.csv')
df['Date'] = pd.to_datetime(df['Date'])

# Filter for special Sundays
special_sundays = df[df['is_special_sunday'] == 1]
```

### Create basic features
```python
df['month'] = df['Date'].dt.month
df['quarter'] = df['Date'].dt.quarter
df['is_holiday'] = (df['DayType'] == 'Ngày lễ').astype(int)
```

### Run basic model
```python
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split

# Prepare features
features = ['month', 'quarter', 'is_special_sunday', 'is_holiday', 
            'Category_F_Solo', 'Category_F_Bộ']
X = pd.get_dummies(df[features])
y = df['Quantity']

# Split and train
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, shuffle=False
)

model = XGBRegressor(n_estimators=100, max_depth=5)
model.fit(X_train, y_train)
predictions = model.predict(X_test)
```

---

**Document Version**: 1.0  
**Last Updated**: 2024  
**Contact**: Data Science Team
