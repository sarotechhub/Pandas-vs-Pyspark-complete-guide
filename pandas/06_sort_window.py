"""
PANDAS: Sorting & Window Functions
═══════════════════════════════════

This module demonstrates how to:
1. Sort by single and multiple columns
2. Ranking and dense ranking
3. Row numbers
4. Lag and lead (offset functions)
5. Running totals and cumulative operations
6. Window functions using groupby + transform

Key Concepts:
- sort_values(): Sort DataFrame
- rank(), dense_rank(): Ranking functions
- shift(): Lag/Lead offset
- cumsum(), cumprod(): Cumulative operations
- groupby().transform(): Window operations
"""

import pandas as pd
import numpy as np

# Load data
DATA_PATH = '../data/sample_data.csv'
df = pd.read_csv(DATA_PATH, parse_dates=['hire_date'])

# Sort by salary for consistent ordering
df = df.sort_values('salary', ascending=False).reset_index(drop=True)

print("=" * 80)
print("ORIGINAL DATA (Sorted by Salary DESC)")
print("=" * 80)
print(df)

# ============================================================================
# 1. SORT: SINGLE & MULTIPLE COLUMNS
# ============================================================================

print("\n" + "=" * 80)
print("1. SORT: SINGLE & MULTIPLE COLUMNS")
print("=" * 80)

# Sort single column ascending
print("\n✓ Sort by Salary Ascending:")
result = df.sort_values('salary', ascending=True)
print(result[['name', 'salary']].head())

# Sort descending
print("\n✓ Sort by Salary Descending:")
result = df.sort_values('salary', ascending=False)
print(result[['name', 'salary']].head())

# Sort multiple columns
print("\n✓ Sort by Department, then Salary:")
result = df.sort_values(['department', 'salary'], ascending=[True, False])
print(result[['name', 'department', 'salary']].head(8))

# Sort with mixed ascending/descending
print("\n✓ Sort by Age Ascending, then Salary Descending:")
result = df.sort_values(['age', 'salary'], ascending=[True, False])
print(result[['name', 'age', 'salary']].head())

# ============================================================================
# 2. RANK (Tie handling)
# ============================================================================

print("\n" + "=" * 80)
print("2. RANK (Handles ties)")
print("=" * 80)

# Rank by salary (1 = highest)
print("\n✓ Rank by Salary (ascending=False):")
df_rank = df.copy()
df_rank['salary_rank'] = df_rank['salary'].rank(ascending=False)
print(df_rank[['name', 'salary', 'salary_rank']])

# Dense rank (no gaps in ranking)
print("\n✓ Dense Rank (no gaps):")
df_rank['salary_dense_rank'] = df_rank['salary'].rank(method='dense', ascending=False)
print(df_rank[['name', 'salary', 'salary_rank', 'salary_dense_rank']].head(5))

# Different ranking methods
print("\n✓ Ranking Methods:")
df_test = pd.DataFrame({
    'name': ['A', 'B', 'C', 'D'],
    'score': [80, 80, 90, 85]
})
df_test['average'] = df_test['score'].rank(method='average')
df_test['min'] = df_test['score'].rank(method='min')
df_test['max'] = df_test['score'].rank(method='max')
df_test['dense'] = df_test['score'].rank(method='dense')
print(df_test)

# ============================================================================
# 3. RANKING BY GROUP (Window Function Style)
# ============================================================================

print("\n" + "=" * 80)
print("3. RANKING BY GROUP")
print("=" * 80)

# Rank within department
print("\n✓ Rank Salary Within Department:")
df_group = df.copy()
df_group['dept_salary_rank'] = df_group.groupby('department')['salary'].rank(ascending=False)
result = df_group.sort_values(['department', 'dept_salary_rank'])
print(result[['name', 'department', 'salary', 'dept_salary_rank']].head(8))

# ============================================================================
# 4. ROW NUMBER (Sequential numbering)
# ============================================================================

print("\n" + "=" * 80)
print("4. ROW NUMBER")
print("=" * 80)

# Row number (1, 2, 3...)
print("\n✓ Row Number:")
df_row = df.copy()
df_row['row_num'] = range(1, len(df_row) + 1)
print(df_row[['name', 'salary', 'row_num']].head())

# Row number by group
print("\n✓ Row Number Within Department:")
df_row['dept_row_num'] = df_row.groupby('department').cumcount() + 1
result = df_row.sort_values('department')
print(result[['name', 'department', 'dept_row_num']].head(8))

# ============================================================================
# 5. LAG & LEAD (Offset functions)
# ============================================================================

print("\n" + "=" * 80)
print("5. LAG & LEAD (Offset functions)")
print("=" * 80)

# Sort by salary for window
df_window = df.sort_values('salary', ascending=False).reset_index(drop=True)

# LAG - Previous row value
print("\n✓ LAG - Previous Salary:")
df_window['prev_salary'] = df_window['salary'].shift(1)
print(df_window[['name', 'salary', 'prev_salary']].head())

# LEAD - Next row value
print("\n✓ LEAD - Next Salary:")
df_window['next_salary'] = df_window['salary'].shift(-1)
print(df_window[['name', 'salary', 'next_salary']].head())

# Lag with group
print("\n✓ LAG Within Department:")
df_window['prev_dept_salary'] = df_window.groupby('department')['salary'].shift(1)
result = df_window.sort_values('department')
print(result[['name', 'department', 'salary', 'prev_dept_salary']].head(8))

# ============================================================================
# 6. DIFFERENCE FROM LAG (Year-over-Year style)
# ============================================================================

print("\n" + "=" * 80)
print("6. SALARY DIFFERENCE FROM PREVIOUS")
print("=" * 80)

df_diff = df_window.copy()
df_diff['salary_diff'] = df_diff['salary'] - df_diff['prev_salary']
df_diff['salary_diff_pct'] = (df_diff['salary_diff'] / df_diff['prev_salary'] * 100).round(2)
print(df_diff[['name', 'salary', 'prev_salary', 'salary_diff', 'salary_diff_pct']].head())

# ============================================================================
# 7. CUMULATIVE SUM (Running Total)
# ============================================================================

print("\n" + "=" * 80)
print("7. CUMULATIVE SUM (Running Total)")
print("=" * 80)

# Cumulative sum
print("\n✓ Cumulative Salary Total:")
df_cum = df.sort_values('salary', ascending=False).reset_index(drop=True)
df_cum['cumsum_salary'] = df_cum['salary'].cumsum()
print(df_cum[['name', 'salary', 'cumsum_salary']])

# Cumulative sum by group
print("\n✓ Cumulative Salary by Department:")
df_cum['dept_cumsum'] = df_cum.groupby('department')['salary'].cumsum()
result = df_cum.sort_values('department')
print(result[['name', 'department', 'salary', 'dept_cumsum']].head(8))

# ============================================================================
# 8. CUMULATIVE PRODUCT & AVERAGE
# ============================================================================

print("\n" + "=" * 80)
print("8. CUMULATIVE PRODUCT & AVERAGE")
print("=" * 80)

# Cumulative product
print("\n✓ Cumulative Product (first 4 salaries):")
df_test = df.head(4).copy()
df_test['cumprod'] = df_test['salary'].cumprod()
print(df_test[['name', 'salary', 'cumprod']])

# Cumulative average
print("\n✓ Cumulative Average:")
df_cum = df.head(5).copy()
df_cum['cumavg'] = df_cum['salary'].expanding().mean()
print(df_cum[['name', 'salary', 'cumavg']])

# ============================================================================
# 9. ROLLING WINDOW (Moving Average)
# ============================================================================

print("\n" + "=" * 80)
print("9. ROLLING WINDOW (Moving Average)")
print("=" * 80)

# Rolling average (3-period window)
print("\n✓ 3-Period Rolling Average:")
df_rolling = df.sort_values('salary', ascending=False).reset_index(drop=True).head(8)
df_rolling['salary_ma_3'] = df_rolling['salary'].rolling(window=3, min_periods=1).mean()
print(df_rolling[['name', 'salary', 'salary_ma_3']])

# Rolling sum
print("\n✓ 3-Period Rolling Sum:")
df_rolling['salary_sum_3'] = df_rolling['salary'].rolling(window=3, min_periods=1).sum()
print(df_rolling[['name', 'salary', 'salary_sum_3']])

# ============================================================================
# 10. NTILE (Percentile Bucketing)
# ============================================================================

print("\n" + "=" * 80)
print("10. NTILE (Percentile Bucketing)")
print("=" * 80)

# Divide into quartiles
print("\n✓ Salary Quartiles (4 buckets):")
df_ntile = df.copy()
df_ntile['salary_quartile'] = pd.qcut(df_ntile['salary'], q=4, labels=['Q1', 'Q2', 'Q3', 'Q4'])
print(df_ntile[['name', 'salary', 'salary_quartile']])

# Percentile rank
print("\n✓ Percentile Rank (0-100):")
df_ntile['salary_percentile'] = df_ntile['salary'].rank(pct=True) * 100
print(df_ntile[['name', 'salary', 'salary_percentile']].head())

# ============================================================================
# 11. GROUPBY TRANSFORM (Window Functions)
# ============================================================================

print("\n" + "=" * 80)
print("11. GROUPBY TRANSFORM (Window Functions)")
print("=" * 80)

# Mean salary by department, broadcast back to each row
print("\n✓ Salary vs Department Average:")
df_transform = df.copy()
df_transform['dept_avg_salary'] = df_transform.groupby('department')['salary'].transform('mean')
df_transform['salary_diff_from_avg'] = df_transform['salary'] - df_transform['dept_avg_salary']
result = df_transform.sort_values('department')
print(result[['name', 'department', 'salary', 'dept_avg_salary', 'salary_diff_from_avg']].head(8))

# Rank within transform
print("\n✓ Rank Within Department (using transform):")
df_transform['dept_rank'] = df_transform.groupby('department')['salary'].transform(
    lambda x: x.rank(ascending=False)
)
result = df_transform.sort_values(['department', 'dept_rank'])
print(result[['name', 'department', 'salary', 'dept_rank']].head(8))

# ============================================================================
# 12. FIRST & LAST BY GROUP
# ============================================================================

print("\n" + "=" * 80)
print("12. FIRST & LAST BY GROUP")
print("=" * 80)

print("\n✓ First and Last Salary in Department:")
df_sorted = df.sort_values('salary', ascending=False)
first_last = df_sorted.groupby('department')['salary'].agg(['first', 'last'])
print(first_last)

# ============================================================================
# 13. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("13. KEY PANDAS SORTING & WINDOW APIS")
print("=" * 80)

summary = """
SORTING:
  • df.sort_values('col')          - Sort single column
  • df.sort_values(['c1', 'c2'])   - Sort multiple columns
  • ascending=True/False           - Ascending or descending
  • ascending=[True, False]        - Mixed directions

RANKING:
  • df['col'].rank()               - Rank with ties
  • .rank(method='dense')          - Dense rank (no gaps)
  • .rank(method='average')        - Average rank for ties
  • .rank(method='min'/'max')      - Min/max for ties
  • .rank(ascending=False)         - Rank descending

GROUPBY RANKING:
  • .groupby('col')['col'].rank()  - Rank within group

ROW NUMBERS:
  • range(1, len(df) + 1)          - Sequential numbers
  • .groupby().cumcount() + 1      - Numbers within group

LAG & LEAD:
  • df['col'].shift(1)             - LAG (previous value)
  • df['col'].shift(-1)            - LEAD (next value)
  • .groupby().shift()             - LAG/LEAD within group

CUMULATIVE:
  • df['col'].cumsum()             - Cumulative sum
  • df['col'].cumprod()            - Cumulative product
  • df['col'].expanding().mean()   - Cumulative average

ROLLING:
  • df['col'].rolling(3).mean()    - 3-period rolling average
  • .rolling(3).sum()              - Rolling sum

PERCENTILE:
  • pd.qcut(df['col'], q=4)        - Quartiles
  • df['col'].rank(pct=True)       - Percentile rank (0-1)

WINDOW FUNCTIONS:
  • .groupby().transform('mean')   - Broadcast mean to each row
  • .groupby().transform(lambda x: x.rank()) - Rank within group
  • .groupby().agg(['first', 'last']) - First/last values

FIRST/LAST:
  • .groupby()['col'].first()      - First value in group
  • .groupby()['col'].last()       - Last value in group
"""
print(summary)

print("\n✓ All sorting and window operations executed successfully!")
