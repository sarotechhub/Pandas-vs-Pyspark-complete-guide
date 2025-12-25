"""
PANDAS: Apply & UDF (User Defined Functions)
═════════════════════════════════════════════

This module demonstrates how to:
1. apply() for custom functions
2. Performance comparison: apply vs vectorized
3. Different axes (rows vs columns)
4. Lambda vs named functions
5. Best practices and warnings
"""

import pandas as pd
import numpy as np
import time

# Load data
DATA_PATH = '../data/sample_data.csv'
df = pd.read_csv(DATA_PATH, parse_dates=['hire_date'])

print("=" * 80)
print("APPLY & UDF IN PANDAS")
print("=" * 80)

# ============================================================================
# 1. APPLY ON SERIES
# ============================================================================

print("\n" + "=" * 80)
print("1. APPLY ON SERIES (Column)")
print("=" * 80)

# Simple apply with lambda
print("\n✓ Apply Lambda to Series:")
result = df['salary'].apply(lambda x: x * 1.1)  # 10% raise
print(result.head())

# Apply with named function
print("\n✓ Apply Named Function:")
def categorize_salary(salary):
    if salary >= 85000:
        return 'Executive'
    elif salary >= 70000:
        return 'Senior'
    else:
        return 'Junior'

result = df['salary'].apply(categorize_salary)
print(result.head())

# Apply multiple returns
print("\n✓ Apply with Multiple Returns (Series to DataFrame):")
def parse_name(name):
    parts = name.split()
    return pd.Series({'first': parts[0], 'last': parts[1]})

result = df['name'].apply(parse_name)
print(result.head())

# ============================================================================
# 2. APPLY ON DATAFRAME (Rows)
# ============================================================================

print("\n" + "=" * 80)
print("2. APPLY ON DATAFRAME (Rows)")
print("=" * 80)

# Apply across rows (axis=1)
print("\n✓ Apply Across Rows (axis=1):")
def calculate_total_comp(row):
    return row['salary'] + row['bonus']

result = df.apply(calculate_total_comp, axis=1)
print(result.head())

# Complex row operation
print("\n✓ Complex Row Operation:")
def classify_employee(row):
    if row['salary'] > 80000 and row['age'] > 30:
        return 'Senior Expert'
    elif row['salary'] > 70000:
        return 'Senior'
    else:
        return 'Junior'

result = df.apply(classify_employee, axis=1)
print(result.head())

# ============================================================================
# 3. APPLY ON COLUMNS (axis=0)
# ============================================================================

print("\n" + "=" * 80)
print("3. APPLY ON COLUMNS (axis=0)")
print("=" * 80)

# Apply to each column
print("\n✓ Apply Function to Each Column:")
numeric_df = df[['salary', 'bonus', 'age']].copy()
result = numeric_df.apply(lambda col: col.max() - col.min())
print(result)

# ============================================================================
# 4. APPLY WITH ADDITIONAL ARGUMENTS
# ============================================================================

print("\n" + "=" * 80)
print("4. APPLY WITH ADDITIONAL ARGUMENTS")
print("=" * 80)

# Apply with args
print("\n✓ Apply with Additional Arguments:")
def multiply_by_factor(value, factor):
    return value * factor

result = df['salary'].apply(multiply_by_factor, args=(1.2,))
print(result.head())

# Apply with kwargs
print("\n✓ Apply with Keyword Arguments:")
def apply_discount(salary, discount=0.1):
    return salary * (1 - discount)

result = df['salary'].apply(apply_discount, discount=0.15)
print(result.head())

# ============================================================================
# 5. MAP (Series Only) VS APPLY
# ============================================================================

print("\n" + "=" * 80)
print("5. MAP VS APPLY")
print("=" * 80)

# map() with dictionary
print("\n✓ map() with Dictionary:")
dept_map = {
    'Engineering': 'ENG',
    'Sales': 'SAL',
    'Marketing': 'MKT',
    'HR': 'HR'
}
result = df['department'].map(dept_map)
print(result.head())

# map() with function
print("\n✓ map() with Function:")
result = df['department'].map(lambda x: x.upper())
print(result.head())

# ============================================================================
# 6. APPLYMAP / MAP (DataFrame Element-wise)
# ============================================================================

print("\n" + "=" * 80)
print("6. APPLYMAP (Element-wise)")
print("=" * 80)

# applymap applies to every element
print("\n✓ applymap() - Format All Values:")
numeric_df = df[['salary', 'bonus']].head(3).copy()
result = numeric_df.applymap(lambda x: f"${x:,.0f}")
print(result)

# ============================================================================
# 7. PERFORMANCE: APPLY VS VECTORIZED
# ============================================================================

print("\n" + "=" * 80)
print("7. PERFORMANCE: APPLY VS VECTORIZED")
print("=" * 80)

# Create larger dataset
large_df = pd.concat([df] * 100, ignore_index=True)

# Method 1: Apply (SLOW)
start = time.time()
result_apply = large_df['salary'].apply(lambda x: x * 1.1)
apply_time = time.time() - start

# Method 2: Vectorized (FAST)
start = time.time()
result_vectorized = large_df['salary'] * 1.1
vectorized_time = time.time() - start

print(f"\n✓ Performance Comparison ({len(large_df)} rows):")
print(f"  apply():      {apply_time:.6f} seconds")
print(f"  vectorized:   {vectorized_time:.6f} seconds")
print(f"  Speedup:      {apply_time/vectorized_time:.1f}x faster with vectorized!")

# ============================================================================
# 8. WHEN TO USE APPLY
# ============================================================================

print("\n" + "=" * 80)
print("8. WHEN TO USE APPLY")
print("=" * 80)

summary = """
✓ USE APPLY WHEN:
  - Logic cannot be vectorized
  - Working with complex conditions
  - Calling external functions
  - Returning multiple values per row

✗ AVOID APPLY WHEN:
  - Simple arithmetic operations (use vectorized)
  - Can use built-in methods (.str, .dt, etc.)
  - Performance is critical

EXAMPLE - AVOID APPLY:
  # SLOW
  df['salary_pct'] = df.apply(lambda row: (row['bonus'] / row['salary']), axis=1)
  
  # FAST (Vectorized)
  df['salary_pct'] = df['bonus'] / df['salary']
"""
print(summary)

# ============================================================================
# 9. TRANSFORM (Better than apply for groups)
# ============================================================================

print("\n" + "=" * 80)
print("9. TRANSFORM (GroupBy with Apply)")
print("=" * 80)

# Transform for group operations
print("\n✓ Transform - Broadcast Result Back to Each Row:")
result = df.groupby('department')['salary'].transform(lambda x: x.mean())
print(result.head())

# ============================================================================
# 10. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("10. KEY PANDAS APPLY APIS")
print("=" * 80)

summary = """
SERIES APPLY:
  • df['col'].apply(func)          - Apply to Series
  • df['col'].apply(lambda x: ...) - With lambda
  • df['col'].apply(func, args=(a,)) - With arguments

DATAFRAME APPLY:
  • df.apply(func)                 - Apply to columns (axis=0)
  • df.apply(func, axis=1)         - Apply to rows
  • df.apply(func, args=(arg,))    - With arguments

MAPPING:
  • df['col'].map(dict)            - Map values with dict
  • df['col'].map(func)            - Map with function
  • df.applymap(func)              - Element-wise apply

TRANSFORM:
  • df.groupby('col').transform(f) - Apply & broadcast result
  • df[col].transform(func)        - Transform Series

WHEN TO USE:
  • apply(): Complex logic, multiple columns
  • map(): Value substitution, Series only
  • vectorized: Simple arithmetic, performance
  • transform(): GroupBy operations

PERFORMANCE:
  • Vectorized ~100x faster than apply()
  • Use df['col'] * 2 instead of apply(lambda x: x*2)
  • Consider .str, .dt for string/datetime
"""
print(summary)

print("\n✓ All apply operations executed successfully!")
