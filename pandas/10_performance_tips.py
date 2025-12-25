"""
PANDAS: PERFORMANCE TIPS
════════════════════════

This module demonstrates how to:
1. Optimize memory usage
2. Choose correct dtypes
3. Use caching and indexing
4. Avoid common performance pitfalls
5. Vectorized operations vs loops
"""

import pandas as pd
import numpy as np
import time

# Load data
DATA_PATH = '../data/sample_data.csv'
df = pd.read_csv(DATA_PATH, parse_dates=['hire_date'])

print("=" * 80)
print("PERFORMANCE TIPS IN PANDAS")
print("=" * 80)
print(f"\nDataFrame shape: {df.shape}")
print(f"Columns: {list(df.columns)}")

# ============================================================================
# 1. MEMORY OPTIMIZATION - CHECK USAGE
# ============================================================================

print("\n" + "=" * 80)
print("1. MEMORY USAGE ANALYSIS")
print("=" * 80)

print("\n✓ Default Memory Usage:")
print(df.memory_usage(deep=True))
print(f"\nTotal memory: {df.memory_usage(deep=True).sum() / 1024:.2f} KB")

# ============================================================================
# 2. DTYPE OPTIMIZATION
# ============================================================================

print("\n" + "=" * 80)
print("2. DTYPE OPTIMIZATION")
print("=" * 80)

print("\n✓ Current dtypes:")
print(df.dtypes)

# Optimize integer columns
print("\n✓ Optimize Integer Columns (int64 → int32):")
df_opt = df.copy()
df_opt['employee_id'] = df_opt['employee_id'].astype('int32')  # Save memory
df_opt['age'] = df_opt['age'].astype('int32')
print(f"Before: {df['employee_id'].dtype}, {df['age'].dtype}")
print(f"After:  {df_opt['employee_id'].dtype}, {df_opt['age'].dtype}")
print(f"Memory saved: {(df.memory_usage(deep=True).sum() - df_opt.memory_usage(deep=True).sum()) / 1024:.2f} KB")

# ============================================================================
# 3. CATEGORY DTYPE FOR LOW CARDINALITY
# ============================================================================

print("\n" + "=" * 80)
print("3. CATEGORY DTYPE FOR LOW CARDINALITY COLUMNS")
print("=" * 80)

print("\n✓ Before using category dtype:")
print(f"  Department (object): {df['department'].memory_usage(deep=True)} bytes")

df_opt['department'] = df_opt['department'].astype('category')
print(f"✓ After using category dtype:")
print(f"  Department (category): {df_opt['department'].memory_usage(deep=True)} bytes")

print(f"\n✓ Unique departments: {df_opt['department'].nunique()}")
print(f"  Categories: {list(df_opt['department'].cat.categories)}")

# ============================================================================
# 4. COPY VS VIEW (MEMORY EFFICIENT)
# ============================================================================

print("\n" + "=" * 80)
print("4. COPY VS VIEW - AVOID UNNECESSARY COPIES")
print("=" * 80)

print("\n✓ Default behavior (copy):")
df_copy = df[['name', 'salary']]  # Creates copy
df_copy['salary'] = df_copy['salary'] * 1.1

print("  df.salary:", df['salary'].iloc[0])
print("  df_copy.salary:", df_copy['salary'].iloc[0])
print("  → df not modified (separate copy)")

print("\n✓ Careful with views (sharing memory):")
df_view = df[['name', 'salary']].copy()  # Explicit copy
df_view['new_col'] = 100
print(f"  Created new column without affecting original DataFrame")

# ============================================================================
# 5. EFFICIENT SELECTION
# ============================================================================

print("\n" + "=" * 80)
print("5. EFFICIENT SELECTION")
print("=" * 80)

print("\n✓ Select only needed columns (reduces memory):")
df_small = df[['name', 'salary', 'department']]
print(f"Original: {df.memory_usage(deep=True).sum() / 1024:.2f} KB")
print(f"Selected: {df_small.memory_usage(deep=True).sum() / 1024:.2f} KB")

print("\n✓ Use usecols when reading:")
df_read = pd.read_csv(DATA_PATH, usecols=['name', 'salary', 'department'])
print(f"Read with usecols: {df_read.memory_usage(deep=True).sum() / 1024:.2f} KB")

# ============================================================================
# 6. VECTORIZED OPERATIONS VS LOOPS
# ============================================================================

print("\n" + "=" * 80)
print("6. VECTORIZED OPERATIONS VS LOOPS")
print("=" * 80)

# Create larger dataset
large_df = pd.concat([df] * 100, ignore_index=True)
print(f"\nDataFrame size: {len(large_df)} rows")

# Method 1: Loop (SLOW)
print("\n✓ Timing Loop Approach...")
start = time.time()
result_loop = []
for idx, row in large_df.iterrows():
    if row['salary'] > 70000:
        result_loop.append(f"{row['name']}: {row['salary']}")
loop_time = time.time() - start

# Method 2: Vectorized (FAST)
print("✓ Timing Vectorized Approach...")
start = time.time()
mask = large_df['salary'] > 70000
result_vec = large_df[mask].apply(
    lambda x: f"{x['name']}: {x['salary']}",
    axis=1
)
vec_time = time.time() - start

# Method 3: Pure NumPy (FASTEST)
print("✓ Timing Pure NumPy...")
start = time.time()
mask = large_df['salary'].values > 70000
result_numpy = f"Filtered {mask.sum()} employees"
numpy_time = time.time() - start

print(f"\n✓ Results ({len(large_df)} rows):")
print(f"  Loop:       {loop_time:.4f} seconds")
print(f"  Vectorized: {vec_time:.4f} seconds ({loop_time/max(vec_time, 0.0001):.1f}x faster)")
print(f"  NumPy:      {numpy_time:.4f} seconds ({loop_time/max(numpy_time, 0.0001):.1f}x faster)")

# ============================================================================
# 7. GROUPBY OPTIMIZATION
# ============================================================================

print("\n" + "=" * 80)
print("7. GROUPBY OPTIMIZATION")
print("=" * 80)

print("\n✓ Specify column types in groupby:")
result = df.groupby('department', sort=False).agg({  # sort=False is faster
    'salary': ['mean', 'count'],
    'age': 'mean'
})
print(result)

print("\n✓ Use named aggregations (cleaner, similar performance):")
result = df.groupby('department', sort=False).agg(
    avg_salary=('salary', 'mean'),
    count=('salary', 'count'),
    avg_age=('age', 'mean')
)
print(result)

# ============================================================================
# 8. INDEXING OPTIMIZATION
# ============================================================================

print("\n" + "=" * 80)
print("8. INDEXING FOR FAST LOOKUPS")
print("=" * 80)

print("\n✓ Set efficient index:")
df_indexed = df.set_index('employee_id')
print(f"Index: {df_indexed.index.name}")

print("\n✓ Fast lookup by index:")
print(df_indexed.loc[2])

print("\n✓ Create multi-index for hierarchical data:")
df_multi = df.set_index(['department', 'employee_id'])
print(f"MultiIndex: {df_multi.index.names}")
print(f"Fast lookup - Finance dept: {len(df_multi.loc['Finance'])}")

# ============================================================================
# 9. CHUNKING FOR LARGE FILES
# ============================================================================

print("\n" + "=" * 80)
print("9. CHUNKING FOR LARGE FILES")
print("=" * 80)

print("\n✓ Read file in chunks (useful for very large files):")
chunk_iter = pd.read_csv(DATA_PATH, chunksize=3)
total_salary = 0
for chunk_num, chunk in enumerate(chunk_iter, 1):
    total_salary += chunk['salary'].sum()
    print(f"  Chunk {chunk_num}: {len(chunk)} rows, sum = ${chunk['salary'].sum():,.0f}")

print(f"Total: ${total_salary:,.0f}")

# ============================================================================
# 10. INPLACE OPERATIONS (CAUTION)
# ============================================================================

print("\n" + "=" * 80)
print("10. INPLACE OPERATIONS")
print("=" * 80)

print("\n✓ Drop duplicate rows efficiently:")
df_test = df.copy()
print(f"Before: {len(df_test)} rows")
df_test.drop_duplicates(inplace=True)  # Modifies in place
print(f"After: {len(df_test)} rows")

print("\n✓ Sort in place (faster):")
df_test.sort_values('salary', inplace=True)
print(f"First 3 by salary:\n{df_test[['name', 'salary']].head(3)}")

# ============================================================================
# 11. AVOID COMMON PITFALLS
# ============================================================================

print("\n" + "=" * 80)
print("11. COMMON PERFORMANCE PITFALLS")
print("=" * 80)

pitfalls = """
✗ SLOW: String operations with apply
  for col in df.columns:
      df[col] = df[col].apply(str.upper)

✓ FAST: Use .str accessor
  df[col] = df[col].str.upper()

✗ SLOW: Repeated DataFrame filtering
  for dept in df['department'].unique():
      subset = df[df['department'] == dept]
      process(subset)

✓ FAST: GroupBy
  for dept, subset in df.groupby('department'):
      process(subset)

✗ SLOW: Appending rows in loop
  for row in rows:
      df = df.append(row)

✓ FAST: Create list then concat
  rows_list = [rows]
  df = pd.concat(rows_list)

✗ SLOW: Chained indexing (hard to optimize)
  df[df['salary'] > 50000]['name'] = value

✓ FAST: Use loc/iloc
  df.loc[df['salary'] > 50000, 'name'] = value

✗ SLOW: Mixed dtypes (object for numbers)
  df = pd.read_csv(file)  # May infer as object

✓ FAST: Specify dtypes
  df = pd.read_csv(file, dtype={'salary': 'float32'})
"""
print(pitfalls)

# ============================================================================
# 12. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("12. KEY PERFORMANCE OPTIMIZATION APIS")
print("=" * 80)

summary = """
MEMORY OPTIMIZATION:
  • df.memory_usage(deep=True)         - Check memory usage
  • df[cols].astype('int32')           - Use smaller int types
  • df[col].astype('category')         - For low cardinality
  • pd.read_csv(usecols=[...])         - Load only needed cols
  • df.copy()                          - Create copy
  • df.copy(deep=False)                - Create shallow copy

SELECTION OPTIMIZATION:
  • df[['col1', 'col2']]               - Select specific columns
  • df.loc[condition, 'col']           - Avoid chained indexing
  • df[df['col'].isin([...])]          - Faster than multiple conditions

VECTORIZED OPERATIONS:
  • df['col'].str.upper()              - String operations
  • df['col'].dt.year                  - DateTime operations
  • np.where(cond, true, false)        - Conditional assignment
  • df.apply(func)                     - Avoid if possible

GROUPBY OPTIMIZATION:
  • df.groupby('col', sort=False)      - sort=False is faster
  • df.groupby('col').agg(func)        - Aggregations
  • df.groupby('col').transform(func)  - Window functions

INDEXING:
  • df.set_index('col')                - Set index for lookups
  • df.loc[idx]                        - Fast index-based access
  • df.set_index(['col1', 'col2'])     - Multi-index

INPLACE OPERATIONS:
  • df.drop_duplicates(inplace=True)   - Modify in place (faster)
  • df.sort_values(inplace=True)       - Sort in place
  • df.fillna(value, inplace=True)     - Fill NAs in place

PERFORMANCE TIPS:
  • Use vectorized over loops (~100x faster)
  • Use built-in over apply (~10x faster)
  • Specify dtypes when reading (~2x faster)
  • Use category for low cardinality
  • Use .str/.dt accessors, not apply
  • Use loc/iloc for selection, not chained
  • Use groupby, not manual loops
"""
print(summary)

print("\n✓ All performance optimization examples executed successfully!")
