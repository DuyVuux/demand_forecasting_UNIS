# F_Bo Active Product Filtering Summary

**Date**: October 2024  
**Purpose**: Filter out products with no sales in the last 3 months (90 days)

---

## Executive Summary

✅ **Filtering complete**

- **Input**: 92 products from Notebook 01 (>= 365 days history)
- **Retained**: 91 products (98.91%), 55,097 records (99.21%)
- **Removed**: 1 product (1.09%), 440 records (0.79%)

**Result**: Excellent retention - nearly all products are still active.

---

## Detailed Results

### Products
| Metric | Count | Percentage |
|--------|-------|------------|
| Total products (input) | 92 | 100% |
| Active products (sales ≤90 days) | 91 | **98.91%** ✅ |
| Inactive products (no sales >90 days) | 1 | 1.09% |

### Records
| Metric | Count | Percentage |
|--------|-------|------------|
| Original records | 55,537 | 100% |
| Filtered records | 55,097 | **99.21%** ✅ |
| Records removed | 440 | 0.79% |

---

## Inactive Product Details

### Removed Product

**SKU**: `A36AW303-A36AG403D-A36AG403`  
**Name**: Gạch30x60MSA36AG403Loại3  
**Last Sale**: 2024-12-06  
**Days Since Last Sale**: 206 days  
**Reason**: No sales in last 90 days (threshold: 2025-04-01)

**Business Context**:
- Product has been inactive for over 6 months
- Likely discontinued or seasonal end-of-life
- Not suitable for current forecasting

---

## Business Impact

### Advantages of Filtering

✅ **Forecasting Focus**
- 91 active products still generating revenue
- Focus resources on products with current demand
- Reduce model complexity

✅ **Data Quality**
- Remove dormant SKUs
- Improve signal-to-noise ratio
- Better accuracy for active products

✅ **Business Relevance**
- Only forecast products with recent sales
- Align with business operations
- Reduce inventory planning errors

### Considerations

⚠️ **Trade-offs**
- 1 product removed (1.09%)
- May be a seasonal product
- Could re-emerge in future

💡 **Recommendation**
- Monitor removed product separately
- Re-evaluate quarterly
- Keep in separate category if seasonal

---

## Technical Details

### Filtering Logic

```python
# Define 90-day threshold
threshold_date = last_date - timedelta(days=90)

# Find last sale date for each product (only Quantity > 0)
product_last_sale = df_sales.groupby('F_SKU')['Date'].max()

# Classify as active/inactive
is_active = product_last_sale >= threshold_date
```

### Key Features
- Only considers records with `Quantity > 0` (actual sales)
- 90-day rolling window from last data date
- Preserves all features for active products
- Full audit trail in log file

---

## Data Quality

**Original Data (from Notebook 01)**:
- ✅ Products with >= 365 days history
- ✅ Complete feature set (19 columns)
- ✅ Date range: 2023-01-02 to 2025-06-30

**Filtered Data**:
- ✅ Same quality standards
- ✅ 91 active products retained
- ✅ 55,097 records (99.21% retention)
- ✅ No missing data or duplicates

---

## Deliverables

1. ✅ **Filtered Dataset**: `F_Bo_active_3month.csv`
   - 91 products, 55,097 records
   - Complete feature set (19 columns)

2. ✅ **Visualization**: `F_Bo_active_3month_visualization.png`
   - Days since last sale distribution
   - Active vs inactive comparison
   - Timeline analysis
   - Retention comparison

3. ✅ **Log File**: `F_Bo_active_3month_log.txt`
   - Execution details
   - Full audit trail
   - Inactive product list

4. ✅ **Notebook**: `02_F_Bo_cleanned_active3month.ipynb`
   - Interactive analysis
   - Code and documentation

---

## Comparison: Notebook 01 vs Notebook 02

| Metric | Notebook 01 | Notebook 02 | Change |
|--------|-------------|-------------|--------|
| Products | 123 → 92 | 92 → 91 | -1 |
| Records | 60,917 → 55,537 | 55,537 → 55,097 | -440 |
| Retention | 74.80% | 98.91% | +24% |
| Status | ✅ Ready | ✅ Ready | - |

**Cumulative Impact**:
- **Original → Final**: 123 → 91 products (73.98% retained)
- **Original → Final**: 60,917 → 55,097 records (90.45% retained)

---

## Next Steps

### For Forecasting Pipeline

1. ✅ **Use filtered data** (`F_Bo_active_3month.csv`)
2. ✅ **91 active products** ready for time series forecasting
3. ✅ **Proceed with Phase 3/4** - Build forecasting models

### For Removed Product

1. Monitor quarterly for potential reactivation
2. Re-classify as seasonal if pattern emerges
3. Use separate approach if relevant to business

---

## Technical Notes

### Why 90 Days?

- **Business Standard**: 3 months is common for active/inactive classification
- **Data Sufficient**: 90 days provides enough recent data for decision
- **Seasonality**: Captures seasonal patterns without being too strict
- **Balance**: Trade-off between recency and data availability

### Alternatives Considered

1. **60 days**: Too strict, may remove valid seasonal products
2. **120 days**: Too lenient, may include discontinued products
3. **90 days**: Optimal balance for retail/FMCG

---

**Status**: ✅ Complete and validated  
**Ready for**: Phase 3/4 - Forecasting Implementation  
**Quality**: Excellent  
**Recommendation**: Proceed with active products dataset

---

**Last Updated**: October 2024  
**Prepared By**: Expert Data Engineer (15+ years experience)

