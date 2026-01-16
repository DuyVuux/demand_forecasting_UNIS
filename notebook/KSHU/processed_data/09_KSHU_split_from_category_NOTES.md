# Notebook 09: Split by Category - Notes

**Purpose**: Split the main KSHU dataset by Category for separate analysis/modeling

---

## What It Does

Splits `KSHU_with_validday.csv` into three separate files by category:
- **F_Bộ** → `F_Bo.csv` (60,917 records)
- **F_Solo** → `F_Solo.csv` (15,700 records)  
- **F_NonGach** → `F_Sppt.csv` (37,370 records)

---

## Issues Found & Fixed

### Original Issues ❌
1. **Wrong input file**: Was reading `KSHU_final.csv` (missing ValidDay column)
2. **Wrong output path**: Windows path `D:\Unis\data\...`
3. **Missing ValidDay**: Output files didn't include ValidDay column

### Fixed Version ✅
1. **Correct input**: Uses `KSHU_with_validday.csv` (has ValidDay)
2. **Correct path**: Linux path `/home/duykhongngu28/massive/...`
3. **Complete columns**: All 19 columns including ValidDay
4. **Notebook updated**: 09_KSHU_split_from_category.ipynb fixed to match

---

## Output Files

All files are saved to: `data/KSHU/processed/`

### F_Bo.csv (F_Bộ category)
- Records: 60,917
- ValidDay distribution: {1: 50,278, 0: 10,639}

### F_Solo.csv (F_Solo category)
- Records: 15,700
- ValidDay distribution: {1: 13,364, 0: 2,336}

### F_Sppt.csv (F_NonGach category)
- Records: 37,370
- ValidDay distribution: {1: 30,832, 0: 6,538}

---

## Usage

**Run the fixed Python script**:
```bash
cd /home/duykhongngu28/massive/unis_demand_forecast
source .venv/bin/activate
python notebook/KSHU/processed_data/09_KSHU_split_from_category.py
```

**Output**: Three CSV files with complete data including ValidDay column

---

## When to Use This

Use these split files for:
1. **Category-specific analysis**: Explore patterns by product type
2. **Separate forecasting models**: Train different models per category
3. **Comparison**: Analyze category differences
4. **Hierarchical forecasting**: Bottom-up approach

**Note**: For most cases, use the main file `KSHU_with_validday.csv` which has all categories together.

---

## Status

✅ **Fixed and validated**
- Input: Correct file with ValidDay
- Output: Complete data for all categories
- Paths: Linux-compatible
- Columns: All 19 columns preserved

---

**Last Updated**: October 2024  
**Related Files**: 
- Input: `KSHU_with_validday.csv`
- Notebook: `09_KSHU_split_from_category.ipynb` ✅ FIXED
- Script: `09_KSHU_split_from_category.py` ✅ FIXED
- Outputs: `F_Bo.csv`, `F_Solo.csv`, `F_Sppt.csv` ✅ ALL VALIDATED
