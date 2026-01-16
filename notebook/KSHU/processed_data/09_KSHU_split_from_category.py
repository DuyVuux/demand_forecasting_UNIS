"""
Split KSHU data by category
Fixed version: Uses KSHU_with_validday.csv with ValidDay column
"""

import pandas as pd
import os

print("="*80)
print("Splitting KSHU Data by Category")
print("="*80)

# Đọc file gốc (có ValidDay column)
input_path = r"/home/duykhongngu28/massive/unis_demand_forecast/data/KSHU/processed/KSHU_with_validday.csv"
df = pd.read_csv(input_path)

print(f"\n1. Input loaded: {df.shape}")
print(f"   Categories: {df['Category'].unique()}")

# Định nghĩa mapping Category -> file xuất
category_to_file = {
    "F_Bộ": "F_Bo.csv",
    "F_Solo": "F_Solo.csv",
    "F_NonGach": "F_Sppt.csv"   # Đổi tên file cho Category = F_NonGach
}

# Xuất từng file vào thư mục processed
output_dir = r"/home/duykhongngu28/massive/unis_demand_forecast/data/KSHU/processed"

print(f"\n2. Splitting and saving files to: {output_dir}")

for cat, filename in category_to_file.items():
    df_sub = df[df["Category"] == cat].copy()
    output_path = os.path.join(output_dir, filename)
    df_sub.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"   ✅ {cat} → {filename}: {len(df_sub)} records")

print("\n" + "="*80)
print("COMPLETED: Category split successful")
print("="*80)

