"""
PANDAS: GroupBy & Aggregations
═══════════════════════════════

This module demonstrates how to:
1. GroupBy single and multiple columns
2. Aggregate with single and multiple functions
3. Named aggregations for readable output
4. Filter after aggregation (having-style)
5. Multiple group keys with reset_index

Key Concepts:
- groupby(): Creates GroupBy object (lazy)
- agg(): Applies aggregation functions
- named_agg(): Creates readable column names
- .agg(func_list): Multiple functions on same column
- .filter(): Post-aggregation filtering
"""

import pandas as pd
import numpy as np

# Load data
DATA_PATH = '../data/sample_data.csv'
df = pd.read_csv(DATA_PATH, parse_dates=['hire_date'])

print("=" * 80)
print("ORIGINAL DATA")
print("=" * 80)
print(df)

# ============================================================================
# 1. GROUPBY SINGLE COLUMN
# ============================================================================

print("\n" + "=" * 80)
print("1. GROUPBY SINGLE COLUMN")
print("=" * 80)

# GroupBy department and count
print("\n✓ Count by Department:")
result = df.groupby('department').size()
print(result)

# GroupBy with single aggregation
print("\n✓ Average Salary by Department:")
result = df.groupby('department')['salary'].mean()
print(result)

# GroupBy with multiple statistics
print("\n✓ Multiple Stats - Sum, Min, Max Salary by Department:")
result = df.groupby('department')['salary'].agg(['sum', 'min', 'max', 'mean'])
print(result)

# ============================================================================
# 2. GROUPBY MULTIPLE COLUMNS
# ============================================================================

print("\n" + "=" * 80)
print("2. GROUPBY MULTIPLE COLUMNS")
print("=" * 80)

# Create age_group column for demo
df['age_group'] = pd.cut(df['age'], bins=[20, 30, 40, 50], labels=['20-30', '30-40', '40+'])

# GroupBy multiple columns
print("\n✓ Count by Department and Age Group:")
result = df.groupby(['department', 'age_group']).size()
print(result)

# GroupBy multiple columns with aggregation
print("\n✓ Average Salary by Department and Age Group:")
result = df.groupby(['department', 'age_group'])['salary'].mean()
print(result)

# ============================================================================
# 3. AGGREGATION FUNCTIONS
# ============================================================================

print("\n" + "=" * 80)
print("3. AGGREGATION FUNCTIONS")
print("=" * 80)

# Single column, multiple functions
print("\n✓ Multiple Functions on Salary by Department:")
result = df.groupby('department')['salary'].agg([
    'count',    # Number of records
    'sum',      # Total
    'mean',     # Average
    'median',   # Median
    'std',      # Standard deviation
    'min',      # Minimum
    'max'       # Maximum
])
print(result)

# Multiple columns with different functions
print("\n✓ Different Functions on Different Columns:")
result = df.groupby('department').agg({
    'salary': ['mean', 'sum'],
    'age': ['mean', 'max'],
    'bonus': 'sum',
    'employee_id': 'count'
})
print(result)

# ============================================================================
# 4. NAMED AGGREGATIONS (agg with Named Tuple)
# ============================================================================

print("\n" + "=" * 80)
print("4. NAMED AGGREGATIONS")
print("=" * 80)

# Named aggregations for readable output
print("\n✓ Named Aggregations:")
result = df.groupby('department').agg(
    avg_salary=('salary', 'mean'),
    total_salary=('salary', 'sum'),
    count=('employee_id', 'count'),
    max_bonus=('bonus', 'max'),
    avg_age=('age', 'mean')
)
print(result)

# Named aggregations with multiple columns
print("\n✓ Named Aggregations (Multiple Groups):")
result = df.groupby(['department', 'age_group']).agg(
    avg_salary=('salary', 'mean'),
    employee_count=('employee_id', 'count'),
    total_bonus=('bonus', 'sum')
).reset_index()
print(result)

# ============================================================================
# 5. CUSTOM AGGREGATION FUNCTIONS
# ============================================================================

print("\n" + "=" * 80)
print("5. CUSTOM AGGREGATION FUNCTIONS")
print("=" * 80)

# Lambda in agg
print("\n✓ Custom Function (range = max - min):")
result = df.groupby('department')['salary'].agg(
    salary_range=lambda x: x.max() - x.min()
)
print(result)

# Custom function
def salary_spread(x):
    """Calculate salary spread as percentage of mean"""
    return ((x.max() - x.min()) / x.mean() * 100)

print("\n✓ Custom Function (salary spread %):")
result = df.groupby('department')['salary'].agg(spread=salary_spread)
print(result)

# ============================================================================
# 6. MULTIPLE AGGREGATIONS ON SAME COLUMN
# ============================================================================

print("\n" + "=" * 80)
print("6. MULTIPLE AGGREGATIONS ON SAME COLUMN")
print("=" * 80)

# Using column dictionary with named agg
print("\n✓ Multiple Aggregations with Custom Names:")
result = df.groupby('department').agg(
    avg_sal=pd.NamedAgg(column='salary', aggfunc='mean'),
    total_sal=pd.NamedAgg(column='salary', aggfunc='sum'),
    emp_count=pd.NamedAgg(column='employee_id', aggfunc='count'),
    max_bonus=pd.NamedAgg(column='bonus', aggfunc='max'),
    avg_age=pd.NamedAgg(column='age', aggfunc='mean')
)
print(result)

# ============================================================================
# 7. GROUPBY WITH MULTIPLE AGGREGATIONS
# ============================================================================

print("\n" + "=" * 80)
print("7. GROUPBY WITH MULTIPLE AGGREGATIONS")
print("=" * 80)

# Multiple aggregations at once
print("\n✓ Multiple Columns with Multiple Functions:")
result = df.groupby('department').agg({
    'salary': ['mean', 'sum', 'std'],
    'bonus': ['mean', 'max'],
    'age': 'mean',
    'employee_id': 'count'
})
print(result)

# ============================================================================
# 8. FILTER AFTER AGGREGATION (HAVING-STYLE)
# ============================================================================

print("\n" + "=" * 80)
print("8. FILTER AFTER AGGREGATION (HAVING)")
print("=" * 80)

# GroupBy and filter on aggregated result
print("\n✓ Departments with Average Salary > 70000:")
result = (df
    .groupby('department')
    .agg(avg_salary=('salary', 'mean'), count=('employee_id', 'count'))
    .filter(lambda x: x['avg_salary'] > 70000)
)
print(result)

# Filter using reset_index
print("\n✓ Departments with More Than 1 Employee:")
result = (df
    .groupby('department')
    .size()
    .reset_index(name='count')
)
result = result[result['count'] > 1]
print(result)

# ============================================================================
# 9. RESET_INDEX (Convert MultiIndex to Columns)
# ============================================================================

print("\n" + "=" * 80)
print("9. RESET_INDEX")
print("=" * 80)

# Reset index for multiple groupby
print("\n✓ Before Reset Index (MultiIndex):")
result = df.groupby(['department', 'age_group'])['salary'].mean()
print(result)
print(f"Type of index: {type(result.index)}")

# Reset index
print("\n✓ After Reset Index (DataFrame):")
result = (df
    .groupby(['department', 'age_group'])
    .agg(avg_salary=('salary', 'mean'))
    .reset_index()
)
print(result)
print(f"Type: {type(result)}")

# ============================================================================
# 10. GROUPBY WITH FUNCTIONS
# ============================================================================

print("\n" + "=" * 80)
print("10. GROUPBY WITH CUSTOM FUNCTIONS")
print("=" * 80)

# Apply custom function to groups
print("\n✓ Custom Function on Groups:")
def group_summary(group):
    return pd.Series({
        'count': len(group),
        'avg_salary': group['salary'].mean(),
        'total_bonus': group['bonus'].sum(),
        'salary_range': group['salary'].max() - group['salary'].min()
    })

result = df.groupby('department').apply(group_summary)
print(result)

# ============================================================================
# 11. GROUPBY + FILTER ON ORIGINAL DATA
# ============================================================================

print("\n" + "=" * 80)
print("11. GROUPBY + FILTER ON ORIGINAL")
print("=" * 80)

# Keep only employees in departments with avg salary > 70000
print("\n✓ Employees in High-Paying Departments:")
high_salary_depts = (df
    .groupby('department')['salary']
    .transform('mean') > 70000
)
result = df[high_salary_depts]
print(result)

# ============================================================================
# 12. GROUPBY STATISTICS
# ============================================================================

print("\n" + "=" * 80)
print("12. GROUPBY STATISTICS")
print("=" * 80)

# Multiple aggregations with describe style
print("\n✓ Multiple Metrics by Department:")
result = df.groupby('department').agg({
    'salary': ['count', 'mean', 'std', 'min', 'max'],
    'bonus': ['mean', 'max'],
    'age': 'mean'
})
print(result)

# ============================================================================
# 13. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("13. KEY PANDAS GROUPBY & AGGREGATION APIS")
print("=" * 80)

summary = """
GROUPBY BASICS:
  • df.groupby('col')              - Group by single column
  • df.groupby(['col1', 'col2'])   - Group by multiple columns
  • .size()                        - Count rows per group
  • .count()                       - Count non-null per column

AGGREGATION FUNCTIONS:
  • .agg('sum')                    - Single function
  • .agg(['sum', 'mean'])          - Multiple functions
  • .agg({'col': 'sum'})           - Function per column
  • .agg(func1=['sum'], func2=...) - Named aggregations
  • .mean(), .sum(), .min(), .max()- Direct functions
  • .std(), .var(), .median()      - Statistical functions

NAMED AGGREGATIONS:
  • .agg(name=('col', 'func'))    - pd.NamedAgg style
  • .agg(
        col1=('col', 'sum'),
        col2=('col', 'mean')
    )                             - Multiple named

CUSTOM FUNCTIONS:
  • .agg(lambda x: x.max() - x.min()) - Lambda
  • .agg(custom_func)              - Custom function
  • .apply(func)                   - Apply to entire group

FILTERING:
  • groupby().filter(lambda x: ...) - Post-aggregation filter
  • groupby().transform(func)       - Broadcast back to original

RESHAPING:
  • .reset_index()                 - Convert index to column
  • .reset_index(drop=True)        - Drop index

STATISTICS:
  • .describe()                    - Summary statistics per group
  • .agg([...])                    - Multiple stats at once

COMMON AGGREGATIONS:
  • count, sum, mean, median
  • min, max, std (std dev), var (variance)
  • first, last, nunique (distinct count)
"""
print(summary)

print("\n✓ All groupby operations executed successfully!")
