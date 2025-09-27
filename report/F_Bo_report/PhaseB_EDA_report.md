## Phase B – EDA Report (Draft)

- Data source: `data/F_Bo/raw/F_Bo.csv`
- Period used: 2023-01-01 .. 2024-12-31 (train/val/test split)
- Forecast horizon: 2025-01-01 .. 2025-09-30
- KPIs to report for Jan–Jun 2025 (actuals available): BA, BA%, MAPE, WAPE

### Sections (to be populated by notebook outputs)
- Trend & Seasonality (weekly/monthly)
- Correlation (price, promo, events if available)
- Missing & outliers summary
- Sparsity per SKU (nonzero rate, intermittency)
- Risk controls to reduce over-forecast (asymmetric loss / quantile forecast)

### KPI definitions for Phase B
- BA (Bias Average) monthly = Forecast − Actual
- BA% = (Forecast − Actual) / Actual
- Average BA by month/quarter = arithmetic mean of BA% (signed)
- Also provide MAPE and WAPE for comparison

### Model-specific preprocessing criteria (summary)
- Classical (ARIMA/ETS/Prophet)
  - Stable series; continuous time index; appropriate granularity (daily/weekly/monthly)
  - Steps: ADF test, seasonal decomposition, transforms (log/diff), time-based interpolation for gaps, seasonality regressors (month dummies, Fourier terms for Prophet)
- Machine Learning (RF/XGBoost/LightGBM)
  - Tabular dataset with lags t-1..t-12, rolling stats, external regressors; robust missing handling; categorical encoding
  - Steps: build lag/rolling window features, price_ratio/discount_flag, event flags; address sparsity (grouping or aggregation for rare SKU); scaling optional for trees
- Deep Learning (LSTM/TCN/Transformer)
  - Sequence inputs with fixed window; normalization; masking/padding for missing; embeddings for categorical; sin/cos time features
  - Steps: create sliding windows, build DataLoaders, save scalers
- LLM+AI Forecasting
  - Structured features + rich metadata + unstructured context (events/reports)
  - Steps: per-SKU textual summaries, metadata store (CSV/JSON), prompt templates and retrieval mapping

### Outlier & Event handling
- Business events (campaign, mega project, public holidays) → flag and keep
- Data errors (wrong input, duplication) → correct or remove
- Document rules and examples in metadata

### Notes
- Favor under-forecast slightly due to high inventory: use asymmetric loss or lower quantile forecasts to reduce risk of forecast > actual.
