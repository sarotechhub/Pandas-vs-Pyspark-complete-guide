"""
PANDAS: Read/Write & Schema Inspection
═════════════════════════════════════════

This module demonstrates how to:
1. Read data from different file formats (CSV, JSON, Parquet)
2. Write data to different file formats
3. Inspect schema, data types, and basic statistics
4. Handle missing values during read operations
"""

import pandas as pd
import numpy as np
import os

# ============================================================================
# 1. READING DATA
# ============================================================================

# PATH to data file (ensure it exists)
DATA_PATH = '../data/sample_data.csv'

print("=" * 80)
print("1. READING CSV DATA")
print("=" * 80)

# Basic CSV read
df = pd.read_csv(DATA_PATH)
print("\n✓ Basic CSV Read:")
print(df)

# Read with specific data types
df_typed = pd.read_csv(
    DATA_PATH,
    dtype={
        'employee_id': 'int64',
        'salary': 'float64',
        'age': 'int32'
    }
)
print("\n✓ CSV Read with Specified Data Types:")
print(df_typed.dtypes)

# Read with custom date parsing
df_dates = pd.read_csv(
    DATA_PATH,
    parse_dates=['hire_date']  # Convert to datetime
)
print("\n✓ CSV Read with Date Parsing:")
print(df_dates.dtypes)
print(df_dates['hire_date'].head())

# Read with column selection
df_subset = pd.read_csv(
    DATA_PATH,
    usecols=['employee_id', 'name', 'department', 'salary']
)
print("\n✓ CSV Read with Column Selection:")
print(df_subset.head())

# Read with missing value handling
df_missing = pd.read_csv(
    DATA_PATH,
    na_values=['NA', 'null', 'N/A', ''],  # Treat these as NaN
    keep_default_na=True
)
print("\n✓ CSV Read with NA Detection:")
print(f"Missing values: {df_missing.isnull().sum().sum()}")

# ============================================================================
# 2. SCHEMA INSPECTION
# ============================================================================

print("\n" + "=" * 80)
print("2. SCHEMA INSPECTION")
print("=" * 80)

df = pd.read_csv(DATA_PATH, parse_dates=['hire_date'])

# DataFrame shape
print(f"\n✓ Shape (rows, columns): {df.shape}")

# Column names and types
print("\n✓ Data Types:")
print(df.dtypes)

# Data types summary
print("\n✓ Info (Memory & Data Types):")
df.info()

# Column names
print("\n✓ Column Names:")
print(df.columns.tolist())

# ============================================================================
# 3. DATA PREVIEW
# ============================================================================

print("\n" + "=" * 80)
print("3. DATA PREVIEW")
print("=" * 80)

# Head - first N rows (default 5)
print("\n✓ Head (First 5 rows):")
print(df.head())

# Tail - last N rows
print("\n✓ Tail (Last 3 rows):")
print(df.tail(3))

# Sample random rows
print("\n✓ Random Sample (2 rows):")
print(df.sample(2, random_state=42))

# ============================================================================
# 4. STATISTICAL SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("4. STATISTICAL SUMMARY")
print("=" * 80)

# Describe - numeric columns only
print("\n✓ Describe (Numeric Statistics):")
print(df.describe())

# Describe with all columns
print("\n✓ Describe All Columns (Include Objects):")
print(df.describe(include='all'))

# Custom percentiles
print("\n✓ Custom Percentiles:")
print(df.describe(percentiles=[0.25, 0.50, 0.75, 0.90, 0.95]))

# Individual statistics
print(f"\n✓ Mean Salary: ${df['salary'].mean():,.2f}")
print(f"✓ Median Age: {df['age'].median()}")
print(f"✓ Std Dev Bonus: ${df['bonus'].std():,.2f}")
print(f"✓ Max Salary: ${df['salary'].max():,.2f}")

# ============================================================================
# 5. WRITING DATA - CSV
# ============================================================================

print("\n" + "=" * 80)
print("5. WRITING DATA - CSV")
print("=" * 80)

# Create output directory if not exists
os.makedirs('../data/output', exist_ok=True)

# Write all data
df.to_csv('../data/output/employees_full.csv', index=False)
print("\n✓ Written to CSV (no index): employees_full.csv")

# Write with index
df.to_csv('../data/output/employees_with_index.csv', index=True)
print("✓ Written to CSV (with index): employees_with_index.csv")

# Write specific columns
df[['employee_id', 'name', 'salary']].to_csv(
    '../data/output/employees_simple.csv',
    index=False
)
print("✓ Written subset to CSV: employees_simple.csv")

# ============================================================================
# 6. WRITING DATA - PARQUET
# ============================================================================

print("\n" + "=" * 80)
print("6. WRITING DATA - PARQUET")
print("=" * 80)

# Write Parquet (columnar format, better compression)
df.to_parquet('../data/output/employees.parquet', index=False)
print("\n✓ Written to Parquet: employees.parquet")

# Read it back
df_parquet = pd.read_parquet('../data/output/employees.parquet')
print("✓ Read from Parquet:")
print(df_parquet.head())

# ============================================================================
# 7. WRITING DATA - JSON
# ============================================================================

print("\n" + "=" * 80)
print("7. WRITING DATA - JSON")
print("=" * 80)

# JSON (record-oriented)
df.to_json('../data/output/employees.json', orient='records')
print("\n✓ Written to JSON (records orientation): employees.json")

# Read JSON back
df_json = pd.read_json('../data/output/employees.json')
print("✓ Read from JSON:")
print(df_json.head())

# JSON (split orientation)
df.to_json('../data/output/employees_split.json', orient='split')
print("\n✓ Written to JSON (split orientation): employees_split.json")

# ============================================================================
# 8. MEMORY OPTIMIZATION
# ============================================================================

print("\n" + "=" * 80)
print("8. MEMORY USAGE")
print("=" * 80)

# Memory usage
print("\n✓ Memory Usage by Column:")
print(df.memory_usage(deep=True))
print(f"\n✓ Total Memory: {df.memory_usage(deep=True).sum() / 1024:.2f} KB")

# Optimize data types
def optimize_dtypes(df):
    """Optimize data types to reduce memory usage."""
    optimized = df.copy()
    
    # Convert int64 to int32 if possible
    for col in optimized.select_dtypes(include=['int64']).columns:
        if optimized[col].max() < 2**31 - 1:
            optimized[col] = optimized[col].astype('int32')
    
    # Convert float64 to float32 if acceptable
    for col in optimized.select_dtypes(include=['float64']).columns:
        optimized[col] = optimized[col].astype('float32')
    
    # Convert object to category for low cardinality
    for col in optimized.select_dtypes(include=['object']).columns:
        if optimized[col].nunique() / len(optimized) < 0.05:
            optimized[col] = optimized[col].astype('category')
    
    return optimized

df_optimized = optimize_dtypes(df)
print("\n✓ Optimized Memory Usage:")
print(f"Original: {df.memory_usage(deep=True).sum() / 1024:.2f} KB")
print(f"Optimized: {df_optimized.memory_usage(deep=True).sum() / 1024:.2f} KB")

# ============================================================================
# 9. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("9. KEY PANDAS APIs")
print("=" * 80)

summary = """
READ APIs:
  • pd.read_csv()          - CSV files
  • pd.read_parquet()      - Parquet files
  • pd.read_json()         - JSON files
  • parse_dates            - Convert columns to datetime
  • dtype, usecols         - Control dtypes and columns
  • na_values              - Custom NA handling

SCHEMA INSPECTION:
  • df.shape               - (rows, columns)
  • df.dtypes              - All column data types
  • df.info()              - Memory and dtypes summary
  • df.columns             - Column names

DATA PREVIEW:
  • df.head(n)             - First N rows
  • df.tail(n)             - Last N rows
  • df.sample(n)           - Random N rows

STATISTICS:
  • df.describe()          - Summary statistics
  • df[col].mean/min/max   - Individual statistics

WRITE APIs:
  • df.to_csv()            - CSV format
  • df.to_parquet()        - Parquet format (columnar)
  • df.to_json()           - JSON format
  • index=False            - Omit row index in output

MEMORY:
  • df.memory_usage()      - Memory per column
  • dtype optimization     - Convert to smaller types
"""
print(summary)

print("\n✓ Execution complete!")
