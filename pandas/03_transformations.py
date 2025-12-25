"""
PANDAS: Transformations
════════════════════════

This module demonstrates how to:
1. Add, modify, and delete columns with assign() and withColumn()
2. Type casting and conversion
3. Conditional logic with np.where()
4. String operations
5. Mathematical operations
6. Explode and split operations
7. Map vs Apply for custom transformations

Key Concepts:
- assign(): Creates new columns (returns new DataFrame)
- loc[]: Modify existing data
- astype(): Change data types
- np.where(): Conditional column creation
- str.methods: String operations
- apply(): Row-wise custom functions
- map(): Value-wise mapping (Series only)
"""

import pandas as pd
import numpy as np

# Load data
DATA_PATH = '../data/sample_data.csv'
df = pd.read_csv(DATA_PATH, parse_dates=['hire_date'])

print("=" * 80)
print("ORIGINAL DATA")
print("=" * 80)
print(df.head(3))

# ============================================================================
# 1. CREATE NEW COLUMNS WITH ASSIGN
# ============================================================================

print("\n" + "=" * 80)
print("1. CREATE NEW COLUMNS WITH assign()")
print("=" * 80)

# Add single column
print("\n✓ Add Single Column (total_comp):")
df_new = df.assign(total_comp=df['salary'] + df['bonus'])
print(df_new[['name', 'salary', 'bonus', 'total_comp']].head())

# Add multiple columns
print("\n✓ Add Multiple Columns:")
df_new = df.assign(
    total_comp=df['salary'] + df['bonus'],
    salary_doubled=df['salary'] * 2,
    name_upper=df['name'].str.upper()
)
print(df_new[['name', 'total_comp', 'salary_doubled', 'name_upper']].head(3))

# Add with function
print("\n✓ Add with Lambda Function:")
df_new = df.assign(
    years_employed=lambda df: (pd.Timestamp.now() - df['hire_date']).dt.days // 365
)
print(df_new[['name', 'hire_date', 'years_employed']].head())

# ============================================================================
# 2. CREATE COLUMNS WITH LOC (Direct Assignment)
# ============================================================================

print("\n" + "=" * 80)
print("2. CREATE COLUMNS WITH loc[] (Direct Assignment)")
print("=" * 80)

# Create new column directly
df_copy = df.copy()
df_copy['total_comp'] = df_copy['salary'] + df_copy['bonus']
print("\n✓ Direct Assignment (df['col'] = ...):")
print(df_copy[['name', 'salary', 'bonus', 'total_comp']].head())

# Assign based on condition
df_copy['salary_level'] = 'Medium'
df_copy.loc[df_copy['salary'] > 80000, 'salary_level'] = 'High'
df_copy.loc[df_copy['salary'] < 65000, 'salary_level'] = 'Low'
print("\n✓ Conditional Assignment (loc with condition):")
print(df_copy[['name', 'salary', 'salary_level']].head())

# ============================================================================
# 3. TYPE CASTING (astype)
# ============================================================================

print("\n" + "=" * 80)
print("3. TYPE CASTING")
print("=" * 80)

# Convert to different types
print("\n✓ Convert salary to int:")
df_copy = df.copy()
df_copy['salary'] = df_copy['salary'].astype('int64')
print(df_copy['salary'].dtype)

# Convert string to int
print("\n✓ Convert employee_id to string:")
df_copy['employee_id'] = df_copy['employee_id'].astype('str')
print(df_copy['employee_id'].dtype)

# Convert object to category
print("\n✓ Convert department to category (saves memory):")
df_copy['department'] = df_copy['department'].astype('category')
print(df_copy['department'].dtype)

# Convert to datetime
df_copy = df.copy()
print("\n✓ Already datetime (from read_csv parse_dates):")
print(df_copy['hire_date'].dtype)

# ============================================================================
# 4. CONDITIONAL LOGIC WITH np.where()
# ============================================================================

print("\n" + "=" * 80)
print("4. CONDITIONAL LOGIC WITH np.where()")
print("=" * 80)

# Simple if-else
print("\n✓ Simple Condition (salary >= 70000):")
df_copy = df.copy()
df_copy['high_earner'] = np.where(df_copy['salary'] >= 70000, 'Yes', 'No')
print(df_copy[['name', 'salary', 'high_earner']].head())

# Nested conditions
print("\n✓ Nested Conditions (Multiple salary brackets):")
df_copy['salary_bracket'] = np.where(
    df_copy['salary'] >= 85000, 'Executive',
    np.where(df_copy['salary'] >= 70000, 'Senior', 'Junior')
)
print(df_copy[['name', 'salary', 'salary_bracket']].head())

# Multiple conditions with arrays
print("\n✓ Multiple Array Conditions:")
df_copy['experience_level'] = np.where(
    (df_copy['age'] >= 35) & (df_copy['salary'] > 75000),
    'Senior Expert',
    'Other'
)
print(df_copy[['name', 'age', 'salary', 'experience_level']].head())

# ============================================================================
# 5. STRING OPERATIONS
# ============================================================================

print("\n" + "=" * 80)
print("5. STRING OPERATIONS")
print("=" * 80)

# String methods (.str accessor)
print("\n✓ Convert to Uppercase:")
df_copy = df.copy()
df_copy['name_upper'] = df_copy['name'].str.upper()
print(df_copy[['name', 'name_upper']].head())

# Lowercase
print("\n✓ Convert to Lowercase:")
df_copy['name_lower'] = df_copy['name'].str.lower()
print(df_copy[['name', 'name_lower']].head(3))

# Extract part of string
print("\n✓ Extract Substring (first 4 characters):")
df_copy['name_short'] = df_copy['name'].str[:4]
print(df_copy[['name', 'name_short']].head())

# String replace
print("\n✓ String Replace (company.com in emails):")
df_copy['email_domain'] = df_copy['email'].str.replace('@company.com', '')
print(df_copy[['email', 'email_domain']].head())

# String split
print("\n✓ Split String (first name from email):")
df_copy['first_name_email'] = df_copy['email'].str.split('.', expand=True)[0]
print(df_copy[['email', 'first_name_email']].head())

# String contains
print("\n✓ String Contains (name contains 'a'):")
df_copy['has_a'] = df_copy['name'].str.contains('a', case=False)
print(df_copy[['name', 'has_a']].head())

# String length
print("\n✓ String Length:")
df_copy['name_length'] = df_copy['name'].str.len()
print(df_copy[['name', 'name_length']].head())

# ============================================================================
# 6. MATHEMATICAL OPERATIONS
# ============================================================================

print("\n" + "=" * 80)
print("6. MATHEMATICAL OPERATIONS")
print("=" * 80)

df_copy = df.copy()

# Arithmetic operations
print("\n✓ Total Compensation (salary + bonus):")
df_copy['total_comp'] = df_copy['salary'] + df_copy['bonus']
print(df_copy[['name', 'salary', 'bonus', 'total_comp']].head())

# Multiplication and division
print("\n✓ Bonus as Percentage of Salary:")
df_copy['bonus_pct'] = (df_copy['bonus'] / df_copy['salary'] * 100).round(2)
print(df_copy[['name', 'salary', 'bonus', 'bonus_pct']].head())

# Power and square root
print("\n✓ Salary Power of 2:")
df_copy['salary_squared'] = df_copy['salary'] ** 2
print(df_copy[['name', 'salary', 'salary_squared']].head(2))

# Log transformation
print("\n✓ Log of Salary (natural log):")
df_copy['salary_log'] = np.log(df_copy['salary'])
print(df_copy[['name', 'salary', 'salary_log']].head())

# Absolute value
print("\n✓ Absolute Values:")
df_copy['bonus_abs'] = np.abs(df_copy['bonus'])
print(df_copy[['bonus', 'bonus_abs']].head(3))

# Rounding
print("\n✓ Rounding Salary to Nearest 1000:")
df_copy['salary_rounded'] = (df_copy['salary'] / 1000).round(0) * 1000
print(df_copy[['salary', 'salary_rounded']].head())

# ============================================================================
# 7. EXPLODE (Split list into rows)
# ============================================================================

print("\n" + "=" * 80)
print("7. EXPLODE")
print("=" * 80)

# Create a column with lists
df_copy = df.copy()
df_copy['skills'] = [
    ['Python', 'SQL'],
    ['Sales', 'Negotiation'],
    ['Python', 'Spark', 'SQL'],
    ['Marketing', 'Analytics'],
    ['Python', 'Excel'],
    ['Java', 'Python', 'SQL'],
    ['HR', 'Communication'],
    ['Marketing', 'Content'],
    ['Sales', 'Excel'],
    ['Python', 'Java', 'Spark']
]

print("\n✓ Before Explode (one row per employee):")
print(df_copy[['name', 'skills']].head(3))

# Explode
df_exploded = df_copy.explode('skills')
print("\n✓ After Explode (one row per skill):")
print(df_exploded[['name', 'skills']].head(8))

# ============================================================================
# 8. APPLY: CUSTOM ROW-WISE TRANSFORMATION
# ============================================================================

print("\n" + "=" * 80)
print("8. APPLY: CUSTOM TRANSFORMATIONS")
print("=" * 80)

df_copy = df.copy()

# Apply function to single column
print("\n✓ Apply to Single Column (Square root):")
df_copy['age_sqrt'] = df_copy['age'].apply(np.sqrt)
print(df_copy[['name', 'age', 'age_sqrt']].head())

# Apply with lambda
print("\n✓ Apply with Lambda (custom logic):")
df_copy['age_group'] = df_copy['age'].apply(lambda x: 'Under 30' if x < 30 else '30+')
print(df_copy[['name', 'age', 'age_group']].head())

# Apply to entire row
print("\n✓ Apply Across Row (full_title):")
def create_title(row):
    return f"{row['name']} - {row['department']}"

df_copy['full_title'] = df_copy.apply(create_title, axis=1)
print(df_copy[['name', 'department', 'full_title']].head())

# Apply with multiple column logic
print("\n✓ Apply with Multiple Columns:")
def classify_employee(row):
    if row['salary'] > 80000 and row['age'] > 30:
        return 'Senior Expert'
    elif row['salary'] > 70000:
        return 'Senior'
    else:
        return 'Junior'

df_copy['classification'] = df_copy.apply(classify_employee, axis=1)
print(df_copy[['name', 'salary', 'age', 'classification']].head())

# ============================================================================
# 9. MAP: VALUE-WISE TRANSFORMATION (Series Only)
# ============================================================================

print("\n" + "=" * 80)
print("9. MAP: VALUE-WISE TRANSFORMATION")
print("=" * 80)

df_copy = df.copy()

# Map with dictionary
print("\n✓ Map Department to Code:")
dept_map = {
    'Engineering': 'ENG',
    'Sales': 'SAL',
    'Marketing': 'MKT',
    'HR': 'HR'
}
df_copy['dept_code'] = df_copy['department'].map(dept_map)
print(df_copy[['department', 'dept_code']].head())

# Map with function
print("\n✓ Map with Function (salary category):")
def salary_category(sal):
    if sal >= 85000:
        return 'A'
    elif sal >= 70000:
        return 'B'
    else:
        return 'C'

df_copy['salary_category'] = df_copy['salary'].map(salary_category)
print(df_copy[['salary', 'salary_category']].head())

# ============================================================================
# 10. CLIP & ROUND
# ============================================================================

print("\n" + "=" * 80)
print("10. CLIP & ROUND")
print("=" * 80)

df_copy = df.copy()

# Clip values to range
print("\n✓ Clip Age (between 25 and 40):")
df_copy['age_clipped'] = df_copy['age'].clip(lower=25, upper=40)
print(df_copy[['name', 'age', 'age_clipped']].head(4))

# Round to specific decimal
print("\n✓ Round (2 decimals):")
df_copy['bonus_rounded'] = df_copy['bonus'].round(2)
print(df_copy[['bonus', 'bonus_rounded']].head(3))

# ============================================================================
# 11. DROP DUPLICATES IN COLUMNS
# ============================================================================

print("\n" + "=" * 80)
print("11. DROP & FILLNA TRANSFORMATIONS")
print("=" * 80)

# Duplicate column values
print("\n✓ Drop Duplicate Departments:")
unique_depts = df['department'].drop_duplicates()
print(unique_depts.values)

# ============================================================================
# 12. RANK & CUMSUM
# ============================================================================

print("\n" + "=" * 80)
print("12. RANK & CUMSUM")
print("=" * 80)

df_copy = df.copy()

# Rank (1 = highest)
print("\n✓ Rank by Salary (1 = highest):")
df_copy['salary_rank'] = df_copy['salary'].rank(ascending=False)
print(df_copy[['name', 'salary', 'salary_rank']].head())

# Cumulative sum
print("\n✓ Cumulative Sum of Salary (sorted):")
df_sorted = df_copy.sort_values('salary', ascending=False).reset_index(drop=True)
df_sorted['salary_cumsum'] = df_sorted['salary'].cumsum()
print(df_sorted[['name', 'salary', 'salary_cumsum']].head())

# ============================================================================
# 13. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("13. KEY PANDAS TRANSFORMATION APIS")
print("=" * 80)

summary = """
CREATE/MODIFY COLUMNS:
  • df.assign(col=expr)            - Create new column(s)
  • df['col'] = value              - Direct assignment
  • df.loc[cond, 'col'] = value    - Conditional assignment

TYPE CASTING:
  • df['col'].astype(type)         - Convert data type
  • df['col'].astype('int64')      - Convert to int
  • df['col'].astype('str')        - Convert to string
  • df['col'].astype('category')   - Convert to category

CONDITIONAL OPERATIONS:
  • np.where(cond, true, false)    - If-else logic
  • np.where(c1, v1, np.where(...))- Nested conditions

STRING METHODS (.str accessor):
  • df['col'].str.upper()          - Uppercase
  • df['col'].str.lower()          - Lowercase
  • df['col'].str[:n]              - Substring
  • df['col'].str.replace(o, n)    - Replace text
  • df['col'].str.split(sep)       - Split into parts
  • df['col'].str.contains(text)   - Check if contains
  • df['col'].str.len()            - String length

MATHEMATICAL:
  • df['col'] + df['col2']         - Addition
  • df['col'] * 2                  - Multiplication
  • df['col'] ** 2                 - Power
  • np.log(df['col'])              - Logarithm
  • np.abs(df['col'])              - Absolute value
  • df['col'].round(n)             - Round to n decimals

CUSTOM TRANSFORMATIONS:
  • df['col'].apply(func)          - Apply to Series
  • df.apply(func, axis=1)         - Apply to rows
  • df.apply(func, axis=0)         - Apply to columns
  • df['col'].apply(lambda x: ...)- Lambda function

MAPPING:
  • df['col'].map(dict)            - Map values with dict
  • df['col'].map(func)            - Map values with function

OTHER:
  • df.explode('col')              - Expand lists to rows
  • df['col'].rank()               - Rank values
  • df['col'].clip(min, max)       - Limit to range
  • df['col'].cumsum()             - Cumulative sum
"""
print(summary)

print("\n✓ All transformations executed successfully!")
