"""
PANDAS: Joins
══════════════

This module demonstrates how to:
1. Inner, Left, Right, and Outer joins
2. Join on single and multiple columns
3. Handle column name conflicts (suffixes)
4. Merge vs join methods
5. Different join types and use cases

Key Concepts:
- merge(): Most flexible join operation
- join(): Index-based joining
- how parameter: 'inner', 'left', 'right', 'outer'
- on parameter: Column(s) to join on
- suffixes: Handle duplicate column names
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

# Create additional DataFrames for joining
print("\n" + "=" * 80)
print("CREATING ADDITIONAL DATASETS FOR JOINING")
print("=" * 80)

# Department details
departments = pd.DataFrame({
    'department': ['Engineering', 'Sales', 'Marketing', 'HR'],
    'dept_manager': ['Alice Johnson', 'Frank Miller', 'Carol White', 'Grace Lee'],
    'budget': [500000, 300000, 250000, 150000]
})
print("\nDepartment Details:")
print(departments)

# Salary grades
salary_grades = pd.DataFrame({
    'employee_id': [1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1010],
    'grade': ['A', 'B', 'A', 'C', 'B', 'A', 'C', 'C', 'B', 'A'],
    'raise_pct': [3.5, 4.0, 3.5, 5.0, 4.0, 3.5, 5.0, 5.0, 4.0, 3.0]
})
print("\nSalary Grades:")
print(salary_grades.head())

# Locations with cost of living
locations = pd.DataFrame({
    'location': ['New York', 'Los Angeles', 'Chicago', 'Houston'],
    'cost_of_living': [105, 110, 100, 98],
    'timezone': ['EST', 'PST', 'CST', 'CST']
})
print("\nLocation Details:")
print(locations)

# ============================================================================
# 1. INNER JOIN (Only matching rows)
# ============================================================================

print("\n" + "=" * 80)
print("1. INNER JOIN (Only matching rows)")
print("=" * 80)

# Inner join on department
print("\n✓ Inner Join on Department:")
result = pd.merge(df, departments, on='department', how='inner')
print(result[['name', 'department', 'salary', 'dept_manager', 'budget']].head())
print(f"Result rows: {len(result)}")

# Inner join on employee_id
print("\n✓ Inner Join on employee_id:")
result = pd.merge(df, salary_grades, on='employee_id', how='inner')
print(result[['name', 'salary', 'grade', 'raise_pct']].head())
print(f"Result rows: {len(result)}")

# ============================================================================
# 2. LEFT JOIN (All from left, matching from right)
# ============================================================================

print("\n" + "=" * 80)
print("2. LEFT JOIN")
print("=" * 80)

# Left join - keep all left rows
print("\n✓ Left Join on Department:")
result = pd.merge(df, departments, on='department', how='left')
print(result[['name', 'department', 'salary', 'dept_manager']].head())
print(f"Result rows: {len(result)}")

# ============================================================================
# 3. RIGHT JOIN (All from right, matching from left)
# ============================================================================

print("\n" + "=" * 80)
print("3. RIGHT JOIN")
print("=" * 80)

# Right join - keep all right rows
print("\n✓ Right Join on Department:")
result = pd.merge(df, departments, on='department', how='right')
print(result[['name', 'department', 'salary', 'dept_manager']].head())

# ============================================================================
# 4. OUTER JOIN (All rows from both)
# ============================================================================

print("\n" + "=" * 80)
print("4. OUTER JOIN (Full Outer)")
print("=" * 80)

# Outer join - keep all rows from both
print("\n✓ Outer Join on Department:")
result = pd.merge(df, departments, on='department', how='outer')
print(result[['name', 'department', 'salary', 'dept_manager', 'budget']])
print(f"Result rows: {len(result)}")

# ============================================================================
# 5. JOIN ON MULTIPLE COLUMNS
# ============================================================================

print("\n" + "=" * 80)
print("5. JOIN ON MULTIPLE COLUMNS")
print("=" * 80)

# Create a dataset with multiple keys
dept_location = pd.DataFrame({
    'department': ['Engineering', 'Engineering', 'Sales', 'Sales', 'Marketing'],
    'location': ['New York', 'Houston', 'Los Angeles', 'Chicago', 'Chicago'],
    'office_code': ['NY01', 'HOU01', 'LA01', 'CHI01', 'CHI02']
})

print("\n✓ Before Join:")
print(df[['name', 'department', 'location']].head())
print("\nDept-Location Table:")
print(dept_location)

# Join on multiple columns
print("\n✓ Join on Multiple Columns (department + location):")
result = pd.merge(df, dept_location, on=['department', 'location'], how='left')
print(result[['name', 'department', 'location', 'office_code']].head())

# ============================================================================
# 6. JOIN ON COLUMNS WITH DIFFERENT NAMES
# ============================================================================

print("\n" + "=" * 80)
print("6. JOIN ON COLUMNS WITH DIFFERENT NAMES")
print("=" * 80)

# Create dataset with different column name
emp_location = pd.DataFrame({
    'emp_location': ['New York', 'Los Angeles', 'New York', 'Chicago', 
                     'Houston', 'New York', 'Los Angeles', 'Chicago', 
                     'Houston', 'New York'],
    'office_type': ['HQ', 'Branch', 'HQ', 'Branch', 'Branch', 'HQ', 'Branch', 'Branch', 'Branch', 'HQ']
})
emp_location['employee_id'] = df['employee_id'].values

print("\n✓ Join on Different Column Names (location vs emp_location):")
result = pd.merge(
    df,
    locations,
    left_on='location',  # Column from left
    right_on='location',  # Column from right
    how='left'
)
print(result[['name', 'location', 'cost_of_living', 'timezone']].head())

# ============================================================================
# 7. HANDLING DUPLICATE COLUMN NAMES (Suffixes)
# ============================================================================

print("\n" + "=" * 80)
print("7. HANDLING DUPLICATE COLUMN NAMES")
print("=" * 80)

# Create conflict - both tables have 'name' column
dept_with_name = pd.DataFrame({
    'department': ['Engineering', 'Sales', 'Marketing', 'HR'],
    'name': ['Tech Dept', 'Sales Dept', 'Marketing Dept', 'HR Dept']
})

print("\n✓ Before Join (name conflict):")
print(f"Employee names: {df['name'].head().tolist()}")
print(f"Department names: {dept_with_name['name'].tolist()}")

# Use suffixes to distinguish
print("\n✓ After Join with Suffixes:")
result = pd.merge(
    df,
    dept_with_name,
    on='department',
    how='left',
    suffixes=('_emp', '_dept')  # _emp for employee, _dept for department
)
print(result[['name_emp', 'department', 'salary', 'name_dept']].head())

# ============================================================================
# 8. INDEX-BASED JOINS (join method)
# ============================================================================

print("\n" + "=" * 80)
print("8. INDEX-BASED JOINS")
print("=" * 80)

# Create DataFrames with indices
emp_indexed = df.set_index('employee_id')
grade_indexed = salary_grades.set_index('employee_id')

print("\n✓ Join on Index:")
result = emp_indexed.join(grade_indexed, how='inner')
print(result[['name', 'salary', 'grade', 'raise_pct']].head())

# ============================================================================
# 9. CHAINED JOINS
# ============================================================================

print("\n" + "=" * 80)
print("9. CHAINED JOINS")
print("=" * 80)

# Join multiple tables
print("\n✓ Multiple Joins (employees → grades → locations):")
result = (df
    .merge(salary_grades, on='employee_id', how='left')
    .merge(locations, on='location', how='left')
)
print(result[['name', 'salary', 'grade', 'location', 'cost_of_living']].head())

# ============================================================================
# 10. CONDITIONAL JOINS (Manual)
# ============================================================================

print("\n" + "=" * 80)
print("10. CONDITIONAL JOINS")
print("=" * 80)

# Create salary bracket table
salary_brackets = pd.DataFrame({
    'bracket': ['Low', 'Medium', 'High'],
    'min_salary': [0, 65000, 80000],
    'max_salary': [65000, 80000, 100000]
})

print("\n✓ Salary Brackets:")
print(salary_brackets)

# Merge based on salary range
print("\n✓ Assign salary brackets (conditional merge):")
result = df.copy()
result['bracket'] = 'Low'
result.loc[result['salary'] >= 65000, 'bracket'] = 'Medium'
result.loc[result['salary'] >= 80000, 'bracket'] = 'High'
print(result[['name', 'salary', 'bracket']].head())

# ============================================================================
# 11. DIFFERENCE BETWEEN MERGE AND JOIN
# ============================================================================

print("\n" + "=" * 80)
print("11. MERGE vs JOIN")
print("=" * 80)

# merge() - column-based
print("\n✓ merge() - Column-based join:")
result_merge = pd.merge(df, departments, on='department', how='left')
print(f"Result shape: {result_merge.shape}")

# join() - index-based
print("\n✓ join() - Index-based join:")
dept_indexed = departments.set_index('department')
result_join = df.set_index('department').join(dept_indexed, how='left')
print(f"Result shape: {result_join.shape}")

# ============================================================================
# 12. ANTI-JOIN & SEMI-JOIN (Using isin)
# ============================================================================

print("\n" + "=" * 80)
print("12. ANTI-JOIN & SEMI-JOIN")
print("=" * 80)

# Semi-join: Keep only matching
print("\n✓ Semi-Join (only employees in grades):")
result = df[df['employee_id'].isin(salary_grades['employee_id'])]
print(result[['name', 'salary']].head())

# Anti-join: Keep non-matching
print("\n✓ Anti-Join (employees NOT in grades):")
result = df[~df['employee_id'].isin(salary_grades['employee_id'])]
print(result[['name', 'salary']])

# ============================================================================
# 13. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("13. KEY PANDAS JOIN APIS")
print("=" * 80)

summary = """
MERGE (Column-based):
  • pd.merge(left, right)          - Inner join (default)
  • pd.merge(left, right, on='col')- Join on specific column
  • pd.merge(left, right, 
        left_on='col1',
        right_on='col2')           - Join on different names

JOIN TYPES:
  • how='inner'                    - Only matching rows
  • how='left'                     - All left rows
  • how='right'                    - All right rows
  • how='outer'                    - All rows from both

MULTIPLE COLUMNS:
  • on=['col1', 'col2']            - Join on multiple columns
  • left_on=[...], right_on=[...]  - Different names

SUFFIXES:
  • suffixes=('_x', '_y')          - Handle duplicate names
  • suffixes=('_left', '_right')   - Custom suffixes

JOIN METHOD (Index-based):
  • df1.join(df2, how='left')      - Join on index
  • df1.join(df2, on='col')        - Join on column

ADVANCED:
  • merge() then merge()           - Chained joins
  • df[df['col'].isin([...])]      - Semi-join
  • df[~df['col'].isin([...])]     - Anti-join

CONDITIONS:
  • loc[]                          - Conditional assignment
  • isin()                         - Check membership
"""
print(summary)

print("\n✓ All join operations executed successfully!")
