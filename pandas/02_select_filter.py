"""
PANDAS: Select & Filter Operations
═══════════════════════════════════

This module demonstrates how to:
1. Select single and multiple columns
2. Use loc and iloc for position-based selection
3. Apply boolean filtering conditions
4. Use isin, between, and query methods
5. Rename and drop columns/rows
6. Filter and select combinations

Key Concepts:
- loc: label-based (column names, boolean conditions)
- iloc: position-based (integer indices)
- Boolean indexing: df[df['col'] > value]
- query(): SQL-like filtering syntax
"""

import pandas as pd
import numpy as np

# Load data
DATA_PATH = '../data/sample_data.csv'
df = pd.read_csv(DATA_PATH, parse_dates=['hire_date'])

print("=" * 80)
print("ORIGINAL DATA")
print("=" * 80)
print(df.head())

# ============================================================================
# 1. COLUMN SELECTION
# ============================================================================

print("\n" + "=" * 80)
print("1. COLUMN SELECTION")
print("=" * 80)

# Select single column (returns Series)
print("\n✓ Select Single Column (returns Series):")
names = df['name']
print(f"Type: {type(names)}")
print(names.head())

# Select single column as DataFrame
print("\n✓ Select Single Column as DataFrame:")
names_df = df[['name']]
print(f"Type: {type(names_df)}")
print(names_df.head())

# Select multiple columns
print("\n✓ Select Multiple Columns:")
subset = df[['employee_id', 'name', 'salary']]
print(subset.head())

# Select columns by data type
print("\n✓ Select Numeric Columns Only:")
numeric_cols = df.select_dtypes(include=[np.number])
print(numeric_cols.head())

# Select string columns
print("\n✓ Select String Columns Only:")
string_cols = df.select_dtypes(include=['object'])
print(string_cols.head())

# ============================================================================
# 2. LOC: LABEL-BASED SELECTION
# ============================================================================

print("\n" + "=" * 80)
print("2. LOC: LABEL-BASED SELECTION")
print("=" * 80)

# loc with row label (index)
print("\n✓ Select Row by Index Label:")
row_0 = df.loc[0]
print(row_0)

# loc with row range (inclusive on both ends!)
print("\n✓ Select Row Range (inclusive):")
rows_1_3 = df.loc[1:3]
print(rows_1_3)

# loc with row and column selection
print("\n✓ Select Rows and Columns:")
subset = df.loc[1:3, ['name', 'salary']]
print(subset)

# loc with boolean condition (most common)
print("\n✓ Select Rows with Condition (salary > 70000):")
high_earners = df.loc[df['salary'] > 70000]
print(high_earners)

# loc with multiple conditions (AND)
print("\n✓ Multiple Conditions (AND):")
result = df.loc[(df['salary'] > 70000) & (df['age'] < 35)]
print(result)

# loc with multiple conditions (OR)
print("\n✓ Multiple Conditions (OR):")
result = df.loc[(df['department'] == 'Engineering') | (df['salary'] > 85000)]
print(result)

# loc with NOT condition
print("\n✓ NOT Condition (NOT in Engineering):")
result = df.loc[~(df['department'] == 'Engineering')]
print(result)

# ============================================================================
# 3. ILOC: POSITION-BASED SELECTION
# ============================================================================

print("\n" + "=" * 80)
print("3. ILOC: POSITION-BASED SELECTION")
print("=" * 80)

# iloc with single row
print("\n✓ Select by Position (row 2):")
print(df.iloc[2])

# iloc with row range
print("\n✓ Select Row Range (positions 1-4, exclusive end):")
print(df.iloc[1:4])

# iloc with row and column positions
print("\n✓ Select Rows and Columns by Position:")
print(df.iloc[0:3, 0:4])

# iloc with specific row and column indices
print("\n✓ Select Specific Rows and Columns:")
print(df.iloc[[0, 2, 4], [1, 3, 4]])

# iloc with negative indices
print("\n✓ Last 3 Rows (negative indices):")
print(df.iloc[-3:])

# iloc with all rows, specific columns
print("\n✓ All Rows, First 3 Columns:")
print(df.iloc[:, 0:3].head())

# ============================================================================
# 4. BOOLEAN FILTERING
# ============================================================================

print("\n" + "=" * 80)
print("4. BOOLEAN FILTERING")
print("=" * 80)

# Direct boolean filtering
print("\n✓ Boolean Filter (salary > 80000):")
high_sal = df[df['salary'] > 80000]
print(high_sal)

# Boolean series
print("\n✓ Boolean Series:")
bool_series = df['salary'] > 70000
print(bool_series)

# Multiple conditions
print("\n✓ Complex Boolean Expression:")
result = df[(df['age'] >= 30) & (df['salary'] < 75000) & (df['department'] != 'HR')]
print(result)

# Filter with .isin()
print("\n✓ Filter with isin() (multiple values):")
departments = ['Engineering', 'Sales']
result = df[df['department'].isin(departments)]
print(result)

# Invert .isin()
print("\n✓ NOT in isin():")
result = df[~df['department'].isin(['HR', 'Marketing'])]
print(result)

# ============================================================================
# 5. BETWEEN & RANGE FILTERS
# ============================================================================

print("\n" + "=" * 80)
print("5. BETWEEN & RANGE FILTERS")
print("=" * 80)

# Between (inclusive)
print("\n✓ Between (salary 60k-80k, inclusive):")
result = df[df['salary'].between(60000, 80000)]
print(result)

# Date range
print("\n✓ Date Range Filter:")
start_date = pd.Timestamp('2020-01-01')
end_date = pd.Timestamp('2021-01-01')
result = df[df['hire_date'].between(start_date, end_date)]
print(result)

# String length filter
print("\n✓ Filter by String Length:")
result = df[df['name'].str.len() > 10]
print(result)

# ============================================================================
# 6. QUERY METHOD (SQL-LIKE SYNTAX)
# ============================================================================

print("\n" + "=" * 80)
print("6. QUERY METHOD (SQL-LIKE SYNTAX)")
print("=" * 80)

# Simple query
print("\n✓ Query: salary > 75000")
result = df.query('salary > 75000')
print(result)

# Query with multiple conditions
print("\n✓ Query: Multiple Conditions")
result = df.query('salary > 70000 and age < 35')
print(result)

# Query with OR
print("\n✓ Query: OR Condition")
result = df.query('department == "Engineering" or department == "Sales"')
print(result)

# Query with isin equivalent
print("\n✓ Query: isin() alternative")
result = df.query('department in ["Engineering", "Sales"]')
print(result)

# ============================================================================
# 7. RENAME COLUMNS
# ============================================================================

print("\n" + "=" * 80)
print("7. RENAME COLUMNS")
print("=" * 80)

# Rename single column
print("\n✓ Rename Single Column:")
df_renamed = df.rename(columns={'salary': 'annual_salary'})
print(df_renamed.columns.tolist())

# Rename multiple columns
print("\n✓ Rename Multiple Columns:")
rename_map = {
    'salary': 'annual_salary',
    'bonus': 'annual_bonus',
    'hire_date': 'start_date'
}
df_renamed = df.rename(columns=rename_map)
print(df_renamed.columns.tolist())

# Rename with function
print("\n✓ Rename with Function (uppercase):")
df_upper = df.rename(columns=str.upper)
print(df_upper.columns.tolist())

# In-place rename
df_copy = df.copy()
df_copy.rename(columns={'salary': 'annual_salary'}, inplace=True)
print(f"\nIn-place rename: {df_copy.columns[3]}")

# ============================================================================
# 8. DROP COLUMNS
# ============================================================================

print("\n" + "=" * 80)
print("8. DROP COLUMNS")
print("=" * 80)

# Drop single column
print("\n✓ Drop Single Column:")
df_dropped = df.drop(columns=['email'])
print(df_dropped.columns.tolist())

# Drop multiple columns
print("\n✓ Drop Multiple Columns:")
df_dropped = df.drop(columns=['email', 'location', 'bonus'])
print(df_dropped.columns.tolist())

# Drop with axis (axis=1 is column, axis=0 is row)
print("\n✓ Drop with axis=1:")
df_dropped = df.drop(['email'], axis=1)
print(df_dropped.columns.tolist())

# Drop if column exists
print("\n✓ Drop Column (errors='ignore'):")
df_dropped = df.drop(columns=['email', 'nonexistent'], errors='ignore')
print(df_dropped.columns.tolist())

# ============================================================================
# 9. DROP ROWS
# ============================================================================

print("\n" + "=" * 80)
print("9. DROP ROWS")
print("=" * 80)

# Drop by index
print("\n✓ Drop Rows by Index:")
df_dropped = df.drop([0, 5])
print(f"Original rows: {len(df)}, After drop: {len(df_dropped)}")

# Drop with condition
print("\n✓ Drop Rows with Condition (salary < 60000):")
df_dropped = df[df['salary'] >= 60000]
print(f"Original rows: {len(df)}, Filtered: {len(df_dropped)}")

# Drop specific index range
print("\n✓ Drop Index Range (2-4):")
df_dropped = df.drop(range(2, 5))
print(f"Original rows: {len(df)}, After drop: {len(df_dropped)}")

# Drop with errors='ignore'
print("\n✓ Drop Index (errors='ignore'):")
df_dropped = df.drop([0, 100, 200], errors='ignore')
print("Dropped existing indices (100, 200 don't exist)")

# ============================================================================
# 10. HEAD & TAIL WITH FILTERS
# ============================================================================

print("\n" + "=" * 80)
print("10. HEAD & TAIL WITH FILTERS")
print("=" * 80)

# Head of filtered data
print("\n✓ Head of Filtered Data:")
result = df[df['department'] == 'Engineering'].head(3)
print(result)

# Tail of filtered data
print("\n✓ Tail of Filtered Data:")
result = df[df['salary'] > 70000].tail(2)
print(result)

# ============================================================================
# 11. COMBINATIONS: SELECT, FILTER, DROP
# ============================================================================

print("\n" + "=" * 80)
print("11. COMBINATIONS")
print("=" * 80)

# Select, filter, rename
print("\n✓ Select + Filter + Rename:")
result = (df[['employee_id', 'name', 'salary', 'department']]
          .query('salary > 70000')
          .rename(columns={'salary': 'annual_salary'}))
print(result)

# Filter, drop, sort
print("\n✓ Filter + Drop + Sort:")
result = (df[df['age'] >= 30]
          .drop(columns=['email', 'location'])
          .sort_values('salary', ascending=False))
print(result.head())

# ============================================================================
# 12. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("12. KEY PANDAS SELECTION & FILTER APIS")
print("=" * 80)

summary = """
COLUMN SELECTION:
  • df['col']                      - Single column (Series)
  • df[['col1', 'col2']]           - Multiple columns (DataFrame)
  • df.select_dtypes(include=[...])- Select by data type

ROW & COLUMN SELECTION (LOC):
  • df.loc[0]                      - Select by index label
  • df.loc[1:3]                    - Range (inclusive both ends)
  • df.loc[cond, ['col1', 'col2']]- Rows and columns
  • df.loc[df['col'] > val]        - Boolean condition

ROW & COLUMN SELECTION (ILOC):
  • df.iloc[0]                     - First row by position
  • df.iloc[1:4]                   - Position range (exclusive end)
  • df.iloc[0:3, 0:4]              - Rows and columns by position
  • df.iloc[-3:]                   - Last 3 rows

BOOLEAN FILTERING:
  • df[df['col'] > val]            - Simple condition
  • df[(df['col1'] > x) & (df['col2'] == y)]  - AND
  • df[(cond1) | (cond2)]          - OR
  • df[~(cond)]                    - NOT
  • df[df['col'].isin([v1, v2])]   - Multiple values
  • df[df['col'].between(a, b)]    - Range (inclusive)

QUERY METHOD (SQL-like):
  • df.query('col > value')        - Simple condition
  • df.query('col1 > x and col2 == y')  - Multiple conditions
  • df.query('col in [v1, v2]')    - isin equivalent

RENAME:
  • df.rename(columns={old: new})  - Rename columns
  • df.rename(columns=str.upper)   - Function-based rename
  • inplace=True                   - Modify in place

DROP:
  • df.drop(columns=['col'])       - Drop column(s)
  • df.drop([0, 1, 2])             - Drop by index
  • df[df['col'] != val]           - Conditional drop
  • errors='ignore'                - Ignore non-existent

DATA PREVIEW:
  • df.head(n)                     - First N rows
  • df.tail(n)                     - Last N rows
  • df.sample(n)                   - Random N rows
"""
print(summary)

print("\n✓ All examples executed successfully!")
