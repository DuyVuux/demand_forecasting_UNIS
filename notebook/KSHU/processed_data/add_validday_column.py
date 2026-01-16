"""
Add ValidDay column to KSHU_with_special_sunday_flag.csv
This creates the complete Phase 2 output with ValidDay flag
"""

import pandas as pd
import numpy as np

print("="*80)
print("Adding ValidDay Column to KSHU Data")
print("="*80)

# Read input
input_path = r"/home/duykhongngu28/massive/unis_demand_forecast/data/KSHU/processed/KSHU_with_special_sunday_flag.csv"
df = pd.read_csv(input_path)
df['Date'] = pd.to_datetime(df['Date'])

print(f"\n1. Input loaded: {df.shape}")

# Create ValidDay column
print("\n2. Creating ValidDay column...")

valid_day_mapping = {
    'Ngày thường': 1,
    'Ngày nghỉ': 0,
    'Ngày lễ': 0
}

df['ValidDay'] = df['DayType'].map(valid_day_mapping)

# Override: Special Sundays are valid days
df.loc[df['is_special_sunday'] == 1, 'ValidDay'] = 1

print(f"   ValidDay Distribution:")
print(f"   {df['ValidDay'].value_counts().sort_index()}")
print(f"   Special Sundays converted to ValidDay=1: {df[df['is_special_sunday']==1]['ValidDay'].sum()} records")

# Save output
output_path = r"/home/duykhongngu28/massive/unis_demand_forecast/data/KSHU/processed/KSHU_with_validday.csv"
df.to_csv(output_path, index=False, encoding='utf-8-sig')
print(f"\n3. ✅ Saved to: {output_path}")
print(f"   Output shape: {df.shape}")
print(f"   Columns: {df.columns.tolist()}")

# Also update the original file
df.to_csv(input_path, index=False, encoding='utf-8-sig')
print(f"\n4. ✅ Updated original file: {input_path}")

print("\n" + "="*80)
print("COMPLETED: ValidDay column added successfully")
print("="*80)

