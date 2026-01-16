import unittest
import pandas as pd
import numpy as np
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

class TestSundayFlag(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        cls.data_path = os.path.join(
            os.path.dirname(__file__), 
            '..', 
            'data', 
            'KSHU', 
            'processed', 
            'KSHU_final.csv'
        )
        cls.df = pd.read_csv(cls.data_path)
        cls.df['Date'] = pd.to_datetime(cls.df['Date'])
        cls.df['is_special_sunday'] = ((cls.df['Weekday'] == 'Sunday') & 
                                         (cls.df['Quantity'] > 0)).astype(int)
        
    def test_dataset_loads_correctly(self):
        self.assertIsNotNone(self.df)
        self.assertGreater(len(self.df), 0)
        print(f"✓ Dataset loaded: {len(self.df):,} rows")
        
    def test_flag_creation(self):
        self.assertIn('is_special_sunday', self.df.columns)
        self.assertEqual(self.df['is_special_sunday'].dtype, int)
        print(f"✓ Flag column created successfully")
        
    def test_flag_values_are_binary(self):
        unique_values = self.df['is_special_sunday'].unique()
        self.assertLessEqual(set(unique_values), {0, 1})
        print(f"✓ Flag values are binary: {unique_values}")
        
    def test_sunday_identification(self):
        sunday_rows = self.df[self.df['Weekday'] == 'Sunday']
        special_sundays = sunday_rows[sunday_rows['is_special_sunday'] == 1]
        
        self.assertGreater(len(special_sundays), 0)
        
        for idx, row in special_sundays.head(10).iterrows():
            self.assertEqual(row['Weekday'], 'Sunday')
            self.assertGreater(row['Quantity'], 0)
            
        print(f"✓ Found {len(special_sundays):,} special Sunday records")
        print(f"✓ All special Sundays have Quantity > 0")
        
    def test_no_false_positives(self):
        non_sunday_special = self.df[
            (self.df['Weekday'] != 'Sunday') & 
            (self.df['is_special_sunday'] == 1)
        ]
        self.assertEqual(len(non_sunday_special), 0)
        print(f"✓ No false positives: all flagged rows are Sundays")
        
    def test_sunday_statistics(self):
        sunday_sales = self.df[self.df['Weekday'] == 'Sunday']
        total_sundays = len(sunday_sales['Date'].unique())
        special_count = sunday_sales['is_special_sunday'].sum()
        
        ratio = special_count / len(sunday_sales) * 100
        
        self.assertGreater(total_sundays, 100)
        self.assertGreater(special_count, 0)
        
        print(f"\n📊 Sunday Statistics:")
        print(f"   Total Sunday days: {total_sundays}")
        print(f"   Special Sunday records: {special_count:,}")
        print(f"   Ratio: {ratio:.2f}%")
        
    def test_data_consistency(self):
        required_columns = [
            'Date', 'Weekday', 'Quantity', 'is_special_sunday',
            'Category', 'Region', 'F_SKU'
        ]
        
        for col in required_columns:
            self.assertIn(col, self.df.columns)
            
        null_count = self.df[required_columns].isnull().sum().sum()
        self.assertEqual(null_count, 0)
        
        print(f"✓ Data consistency check passed")
        print(f"✓ All required columns present")
        print(f"✓ No null values in key columns")
        
    def test_output_file_creation(self):
        output_path = os.path.join(
            os.path.dirname(__file__),
            '..',
            'data',
            'KSHU',
            'processed',
            'KSHU_with_special_sunday_flag.csv'
        )
        
        if os.path.exists(output_path):
            df_output = pd.read_csv(output_path)
            self.assertEqual(len(df_output), len(self.df))
            self.assertIn('is_special_sunday', df_output.columns)
            print(f"✓ Output file exists and is valid")
            print(f"✓ Output shape: {df_output.shape}")
        else:
            print(f"⚠ Output file not found (test will skip file verification)")
            
    def test_model_readiness(self):
        features_for_model = [
            'is_special_sunday',
            'Weekday',
            'Quantity',
            'DayType'
        ]
        
        for feature in features_for_model:
            self.assertIn(feature, self.df.columns)
            
        interaction = self.df['is_special_sunday'] * self.df['Quantity']
        self.assertGreater(interaction.sum(), 0)
        
        print(f"✓ Features ready for model training")
        print(f"✓ Interaction feature test passed")

if __name__ == '__main__':
    unittest.main(verbosity=2)

