"""
PANDAS: Missing Values & Duplicates
════════════════════════════════════

This module demonstrates how to:
1. Detect missing values (isnull, notnull)
2. Handle missing values (fillna, dropna)
3. Fill with different strategies
4. Identify and drop duplicates
5. Forward/backward fill
"""

import pandas as pd
import numpy as np

# Load data
DATA_PATH = '../data/sample_data.csv'
df = pd.read_csv(DATA_PATH, parse_dates=['hire_date'])

# Create a version with missing values for demo
df_missing = df.copy()
df_missing.loc[[2, 5], 'bonus'] = np.nan
df_missing.loc[7, 'age'] = np.nan
df_missing.loc[[0, 4], 'location'] = np.nan

print("=" * 80)
print("DATA WITH MISSING VALUES")
print("=" * 80)
print(df_missing.head(10))

# ============================================================================
# 1. DETECT MISSING VALUES
# ============================================================================

print("\n" + "=" * 80)
print("1. DETECT MISSING VALUES")
print("=" * 80)

# Check for NaN
print("\n✓ isnull() - Check for Missing:")
print(df_missing.isnull().head(10))

# Count missing per column
print("\n✓ Count Missing Values per Column:")
print(df_missing.isnull().sum())

# Check if any missing
print("\n✓ Any Missing Values:")
print(df_missing.isnull().any())

# Percentage missing
print("\n✓ Percentage Missing per Column:")
print((df_missing.isnull().sum() / len(df_missing) * 100).round(2))

# notnull() - inverse of isnull()
print("\n✓ notnull() - Non-missing Values:")
print(df_missing.notnull().head(5))

# ============================================================================
# 2. DROP MISSING VALUES
# ============================================================================

print("\n" + "=" * 80)
print("2. DROP MISSING VALUES")
print("=" * 80)

# Drop rows with ANY missing value
print("\n✓ dropna() - Remove Rows with ANY Missing:")
result = df_missing.dropna()
print(f"Original rows: {len(df_missing)}, After dropna(): {len(result)}")

# Drop rows with missing in specific column
print("\n✓ dropna() - Remove Missing in 'bonus' Column:")
result = df_missing.dropna(subset=['bonus'])
print(f"Original rows: {len(df_missing)}, After dropna(subset=['bonus']): {len(result)}")

# Drop rows with missing in multiple columns
print("\n✓ dropna() - Remove Missing in Multiple Columns:")
result = df_missing.dropna(subset=['bonus', 'age'])
print(f"Rows removed: {len(df_missing) - len(result)}")

# Drop if all values are missing
print("\n✓ dropna(how='all') - Remove if ALL Missing:")
result = df_missing.dropna(how='all')
print(f"Original rows: {len(df_missing)}, After dropna(how='all'): {len(result)}")

# ============================================================================
# 3. FILL MISSING VALUES
# ============================================================================

print("\n" + "=" * 80)
print("3. FILL MISSING VALUES")
print("=" * 80)

# Fill with constant value
print("\n✓ fillna(value) - Fill with Constant:")
result = df_missing.copy()
result['bonus'] = result['bonus'].fillna(0)
result['location'] = result['location'].fillna('Unknown')
print(result[['name', 'bonus', 'location']].head(10))

# Fill with mean
print("\n✓ fillna with Mean:")
result = df_missing.copy()
result['age'] = result['age'].fillna(result['age'].mean())
print(result[['name', 'age']].head(10))

# Fill with median
print("\n✓ fillna with Median:")
result = df_missing.copy()
result['bonus'] = result['bonus'].fillna(result['bonus'].median())
print(result[['name', 'bonus']].head())

# Fill with forward fill (propagate last valid value)
print("\n✓ fillna(method='ffill') - Forward Fill:")
result = df_missing.copy()
result['bonus'] = result['bonus'].fillna(method='ffill')
print(result[['name', 'bonus']].head(10))

# Fill with backward fill
print("\n✓ fillna(method='bfill') - Backward Fill:")
result = df_missing.copy()
result['bonus'] = result['bonus'].fillna(method='bfill')
print(result[['name', 'bonus']].head(10))

# ============================================================================
# 4. FILL WITH INTERPOLATION
# ============================================================================

print("\n" + "=" * 80)
print("4. FILL WITH INTERPOLATION")
print("=" * 80)

# Linear interpolation
print("\n✓ interpolate() - Linear Interpolation:")
test_df = pd.DataFrame({
    'value': [10, np.nan, np.nan, 40, 50]
})
test_df['interpolated'] = test_df['value'].interpolate()
print(test_df)

# ============================================================================
# 5. DETECT DUPLICATES
# ============================================================================

print("\n" + "=" * 80)
print("5. DETECT DUPLICATES")
print("=" * 80)

# Create data with duplicates
df_dup = pd.DataFrame({
    'employee_id': [1001, 1002, 1001, 1003, 1002],
    'name': ['Alice', 'Bob', 'Alice', 'Carol', 'Bob'],
    'salary': [85000, 65000, 85000, 90000, 65000]
})

print("\n✓ Original Data with Duplicates:")
print(df_dup)

# Check for duplicates
print("\n✓ duplicate() - Check Duplicates:")
print(df_dup.duplicated())

# Check on specific column
print("\n✓ Check Duplicates on 'employee_id':")
print(df_dup.duplicated(subset=['employee_id']))

# Mark first occurrence as duplicate
print("\n✓ duplicated(keep=False) - All Duplicates:")
print(df_dup.duplicated(keep=False))

# ============================================================================
# 6. DROP DUPLICATES
# ============================================================================

print("\n" + "=" * 80)
print("6. DROP DUPLICATES")
print("=" * 80)

# Drop all duplicate rows
print("\n✓ drop_duplicates() - Remove All Duplicates:")
result = df_dup.drop_duplicates()
print(result)

# Keep first occurrence
print("\n✓ drop_duplicates(keep='first'):")
result = df_dup.drop_duplicates(keep='first')
print(result)

# Keep last occurrence
print("\n✓ drop_duplicates(keep='last'):")
result = df_dup.drop_duplicates(keep='last')
print(result)

# Drop duplicates on specific column
print("\n✓ drop_duplicates(subset=['employee_id']):")
result = df_dup.drop_duplicates(subset=['employee_id'], keep='first')
print(result)

# ============================================================================
# 7. HANDLE MISSING & DUPLICATES TOGETHER
# ============================================================================

print("\n" + "=" * 80)
print("7. COMPLETE DATA CLEANING")
print("=" * 80)

# Combine operations
print("\n✓ Clean Data: Remove Missing, Then Duplicates:")
df_clean = df_missing.copy()
print(f"Original rows: {len(df_clean)}")

# Remove missing
df_clean = df_clean.dropna()
print(f"After dropna: {len(df_clean)}")

# Remove duplicates
df_clean = df_clean.drop_duplicates()
print(f"After drop_duplicates: {len(df_clean)}")

# ============================================================================
# 8. FILLNA WITH MULTIPLE COLUMNS
# ============================================================================

print("\n" + "=" * 80)
print("8. FILLNA WITH MULTIPLE COLUMNS")
print("=" * 80)

# Fill multiple columns at once
print("\n✓ Fill Multiple Columns:")
result = df_missing.copy()
result = result.fillna({
    'bonus': 0,
    'age': result['age'].mean(),
    'location': 'Unknown'
})
print(result[['name', 'bonus', 'age', 'location']].head(10))

# ============================================================================
# 9. WHERE - CONDITIONAL REPLACEMENT
# ============================================================================

print("\n" + "=" * 80)
print("9. CONDITIONAL REPLACEMENT")
print("=" * 80)

# Replace values with condition
print("\n✓ Replace Based on Condition:")

def categorize_salary(salary):
    """Categorize salary into High, Medium, or Low"""
    if salary > 80000:
        return 'High'
    elif salary > 70000:
        return 'Medium'
    else:
        return 'Low'

result = df.copy()
result['salary_category'] = result['salary'].apply(categorize_salary)
print(result[['name', 'salary', 'salary_category']].head())

# ============================================================================
# 10. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("10. KEY PANDAS MISSING VALUES & DUPLICATES APIS")
print("=" * 80)

summary = """
DETECT MISSING:
  • df.isnull()                    - Check for NaN/None
  • df.notnull()                   - Check for non-null
  • df.isnull().sum()              - Count missing per column
  • df.isnull().any()              - Any missing per column
  • df[col].isna()                 - Check Series

DROP MISSING:
  • df.dropna()                    - Remove rows with ANY null
  • df.dropna(subset=['col'])      - Remove null in specific column
  • df.dropna(how='all')           - Remove if ALL null
  • df.dropna(thresh=n)            - Keep rows with n non-null

FILL MISSING:
  • df.fillna(value)               - Fill with constant
  • df.fillna({col: val})          - Fill multiple columns
  • df.fillna(method='ffill')      - Forward fill
  • df.fillna(method='bfill')      - Backward fill
  • df[col].fillna(df[col].mean()) - Fill with mean
  • df.interpolate()               - Interpolate missing

DETECT DUPLICATES:
  • df.duplicated()                - Check if duplicate
  • df.duplicated(subset=['col'])  - Check specific columns
  • df.duplicated(keep='first')    - Mark duplicates (keep first)
  • df.duplicated(keep='last')     - Mark duplicates (keep last)
  • df.duplicated(keep=False)      - Mark ALL duplicates

DROP DUPLICATES:
  • df.drop_duplicates()           - Remove all duplicates
  • df.drop_duplicates(keep='first')- Keep first occurrence
  • df.drop_duplicates(keep='last') - Keep last occurrence
  • df.drop_duplicates(subset=[...])- Check specific columns

STATISTICS:
  • df.info()                      - Show missing info
  • df.describe()                  - Summary statistics
"""
print(summary)

print("\n✓ All missing values and duplicates operations executed successfully!")
