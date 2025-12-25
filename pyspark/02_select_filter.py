"""
PYSPARK: Select & Filter Operations
════════════════════════════════════

This module demonstrates how to:
1. Select single and multiple columns
2. Filter rows with boolean conditions
3. Use col() expressions
4. Use isin(), between(), and SQL-like conditions
5. Rename and drop columns/rows
6. Multiple condition combinations

Key Differences from Pandas:
- PySpark uses col() function for column expressions
- Filtering returns a new DataFrame (immutable)
- No iloc (position-based) - use limit/take instead
- SQL integration with createOrReplaceTempView()
"""

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.functions import col, when, substring, length

# Initialize Spark Session
spark = SparkSession.builder \
    .appName("PySpark Select & Filter") \
    .master("local[*]") \
    .config("spark.sql.shuffle.partitions", 4) \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

# Load data
DATA_PATH = '../data/sample_data.csv'
df = spark.read \
    .option("header", True) \
    .option("inferSchema", True) \
    .csv(DATA_PATH)

print("=" * 80)
print("ORIGINAL DATA")
print("=" * 80)
df.show(5)

# ============================================================================
# 1. COLUMN SELECTION
# ============================================================================

print("\n" + "=" * 80)
print("1. COLUMN SELECTION")
print("=" * 80)

# Select single column
print("\n✓ Select Single Column:")
df_name = df.select('name')
df_name.show(3)

# Select multiple columns
print("\n✓ Select Multiple Columns:")
df_subset = df.select('employee_id', 'name', 'salary')
df_subset.show(3)

# Select with explicit col() function
print("\n✓ Select with col() Function:")
df_subset = df.select(col('employee_id'), col('name'), col('salary'))
df_subset.show(3)

# Select all columns except some
print("\n✓ Drop Method (opposite of select):")
df_dropped = df.drop('email', 'location')
print(f"Selected {len(df_dropped.columns)} columns")

# Select using string list
print("\n✓ Select Dynamic Column List:")
cols_to_select = ['employee_id', 'name', 'department', 'salary']
df_subset = df.select(cols_to_select)
df_subset.show(2)

# Select with pattern
print("\n✓ Select Columns by Type (SQL):")
df.createOrReplaceTempView("employees")
numeric_df = spark.sql("SELECT employee_id, salary, bonus, age FROM employees")
numeric_df.show(2)

# ============================================================================
# 2. FILTER: SIMPLE CONDITIONS
# ============================================================================

print("\n" + "=" * 80)
print("2. FILTER: SIMPLE CONDITIONS")
print("=" * 80)

# Single condition
print("\n✓ Filter salary > 70000:")
result = df.filter(df['salary'] > 70000)
result.show()

# Filter with col() function (preferred)
print("\n✓ Filter with col() - More Readable:")
result = df.filter(col('salary') > 70000)
result.show()

# Filter with string SQL
print("\n✓ Filter with String SQL:")
result = df.filter("salary > 70000")
result.show()

# String column filter
print("\n✓ Filter String Column (department == 'Engineering'):")
result = df.filter(df['department'] == 'Engineering')
result.show()

# Filter with != (not equal)
print("\n✓ Filter NOT Equal:")
result = df.filter(col('department') != 'HR')
result.show()

# ============================================================================
# 3. FILTER: MULTIPLE CONDITIONS (AND, OR)
# ============================================================================

print("\n" + "=" * 80)
print("3. FILTER: MULTIPLE CONDITIONS")
print("=" * 80)

# AND condition
print("\n✓ AND: salary > 70000 AND age < 35:")
result = df.filter((col('salary') > 70000) & (col('age') < 35))
result.show()

# OR condition
print("\n✓ OR: Engineering OR salary > 85000:")
result = df.filter((col('department') == 'Engineering') | (col('salary') > 85000))
result.show()

# NOT condition
print("\n✓ NOT: NOT in Engineering:")
result = df.filter(~(col('department') == 'Engineering'))
result.show()

# Complex condition
print("\n✓ Complex: (age >= 30 AND salary < 75000) OR department == 'Sales':")
result = df.filter(
    ((col('age') >= 30) & (col('salary') < 75000)) | 
    (col('department') == 'Sales')
)
result.show()

# ============================================================================
# 4. FILTER: ISIN & BETWEEN
# ============================================================================

print("\n" + "=" * 80)
print("4. FILTER: ISIN & BETWEEN")
print("=" * 80)

# isin - multiple values
print("\n✓ isin() - Department in ('Engineering', 'Sales'):")
result = df.filter(col('department').isin(['Engineering', 'Sales']))
result.show()

# NOT isin
print("\n✓ NOT isin() - Department NOT in ('HR', 'Marketing'):")
result = df.filter(~col('department').isin(['HR', 'Marketing']))
result.show()

# Between - numeric (inclusive)
print("\n✓ between() - Salary between 60k and 80k:")
result = df.filter(col('salary').between(60000, 80000))
result.show()

# ============================================================================
# 5. FILTER: STRING OPERATIONS
# ============================================================================

print("\n" + "=" * 80)
print("5. FILTER: STRING OPERATIONS")
print("=" * 80)

# String contains
print("\n✓ Filter: Name Contains 'a' (case-insensitive):")
result = df.filter(col('name').ilike('%a%'))
result.show()

# String starts with
print("\n✓ Filter: Name Starts with 'A':")
result = df.filter(col('name').startswith('A'))
result.show()

# String ends with
print("\n✓ Filter: Email Ends with '.com':")
result = df.filter(col('email').endswith('.com'))
result.show()

# String length
print("\n✓ Filter: Name Length > 10:")
result = df.filter(length(col('name')) > 10)
result.show()

# ============================================================================
# 6. FILTER: NULL VALUES
# ============================================================================

print("\n" + "=" * 80)
print("6. FILTER: NULL VALUES")
print("=" * 80)

# Check for NULL
print("\n✓ Filter: Salary IS NULL:")
result = df.filter(col('salary').isNull())
result.show()

# Check for NOT NULL
print("\n✓ Filter: Salary IS NOT NULL:")
result = df.filter(col('salary').isNotNull())
result.show()

# ============================================================================
# 7. FILTER WITH SQL
# ============================================================================

print("\n" + "=" * 80)
print("7. FILTER WITH SQL")
print("=" * 80)

# Simple SQL filter
print("\n✓ SQL Filter:")
result = spark.sql("""
    SELECT * FROM employees
    WHERE salary > 70000
""")
result.show()

# SQL with multiple conditions
print("\n✓ SQL Multiple Conditions:")
result = spark.sql("""
    SELECT * FROM employees
    WHERE salary > 70000 AND age < 35
""")
result.show()

# SQL with IN clause
print("\n✓ SQL IN Clause:")
result = spark.sql("""
    SELECT * FROM employees
    WHERE department IN ('Engineering', 'Sales')
""")
result.show()

# ============================================================================
# 8. RENAME COLUMNS
# ============================================================================

print("\n" + "=" * 80)
print("8. RENAME COLUMNS")
print("=" * 80)

# Rename single column
print("\n✓ Rename Single Column:")
df_renamed = df.withColumnRenamed('salary', 'annual_salary')
print(f"Columns: {df_renamed.columns[:4]}")

# Rename multiple columns
print("\n✓ Rename Multiple Columns:")
df_renamed = (df
    .withColumnRenamed('salary', 'annual_salary')
    .withColumnRenamed('bonus', 'annual_bonus')
    .withColumnRenamed('hire_date', 'start_date')
)
print(f"Columns: {df_renamed.columns[:5]}")

# Rename with select and alias
print("\n✓ Rename with select() and alias():")
df_renamed = df.select(
    col('employee_id').alias('emp_id'),
    col('name').alias('full_name'),
    col('salary').alias('annual_salary')
)
df_renamed.show(2)

# ============================================================================
# 9. DROP COLUMNS
# ============================================================================

print("\n" + "=" * 80)
print("9. DROP COLUMNS")
print("=" * 80)

# Drop single column
print("\n✓ Drop Single Column:")
df_dropped = df.drop('email')
print(f"Remaining columns: {df_dropped.columns}")

# Drop multiple columns
print("\n✓ Drop Multiple Columns:")
df_dropped = df.drop('email', 'location', 'bonus')
print(f"Remaining columns: {df_dropped.columns}")

# Drop and show
print("\n✓ Drop and Show:")
df.drop('email', 'location').show(2)

# ============================================================================
# 10. LIMIT & TAKE (ROW SELECTION)
# ============================================================================

print("\n" + "=" * 80)
print("10. LIMIT & TAKE")
print("=" * 80)

# Limit - returns DataFrame
print("\n✓ Limit First 3 Rows:")
df.limit(3).show()

# Take - returns list (Action - triggers computation)
print("\n✓ Take First 2 Rows (as list):")
rows = df.take(2)
for row in rows:
    print(f"  {dict(row)}")

# First - returns single Row object
print("\n✓ First Row:")
first_row = df.first()
print(f"  First employee: {first_row['name']}")

# ============================================================================
# 11. DISTINCT & DROP DUPLICATES
# ============================================================================

print("\n" + "=" * 80)
print("11. DISTINCT & DROP DUPLICATES")
print("=" * 80)

# Get distinct departments
print("\n✓ Distinct Departments:")
departments = df.select('department').distinct()
departments.show()

# Count of distinct departments
print("\n✓ Count Distinct:")
spark.sql("SELECT COUNT(DISTINCT department) as dept_count FROM employees").show()

# ============================================================================
# 12. COMBINATIONS: SELECT, FILTER, RENAME
# ============================================================================

print("\n" + "=" * 80)
print("12. COMBINATIONS")
print("=" * 80)

# Select + Filter
print("\n✓ Select + Filter:")
result = (df
    .select('employee_id', 'name', 'salary', 'department')
    .filter(col('salary') > 70000)
)
result.show()

# Filter + Rename
print("\n✓ Filter + Rename:")
result = (df
    .filter(col('age') >= 30)
    .select(
        col('name').alias('full_name'),
        col('salary').alias('annual_salary'),
        col('department')
    )
)
result.show()

# Select + Filter + Rename + Limit
print("\n✓ Select + Filter + Rename + Limit:")
result = (df
    .select('name', 'department', 'salary', 'age')
    .filter((col('salary') > 70000) & (col('age') < 40))
    .withColumnRenamed('salary', 'annual_salary')
    .limit(5)
)
result.show()

# ============================================================================
# 13. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("13. KEY PYSPARK SELECTION & FILTER APIS")
print("=" * 80)

summary = """
COLUMN SELECTION:
  • df.select('col')               - Single column
  • df.select('col1', 'col2')      - Multiple columns
  • df.select(col(...))            - With col() function
  • df.drop('col')                 - Drop column(s)
  • col('name').alias('new_name')  - Rename in select

FILTERING:
  • df.filter(condition)           - Filter rows
  • col('col') > value             - Comparison operators
  • col('col') == 'value'          - Equality
  • col('col') != 'value'          - Not equal
  • (cond1) & (cond2)              - AND
  • (cond1) | (cond2)              - OR
  • ~(cond)                        - NOT

FILTER FUNCTIONS:
  • col('col').isin([v1, v2])      - Multiple values
  • ~col('col').isin([...])        - NOT in
  • col('col').between(a, b)       - Range (inclusive)
  • col('col').isNull()            - IS NULL
  • col('col').isNotNull()         - IS NOT NULL
  • col('col').startswith('a')     - String starts with
  • col('col').endswith('a')       - String ends with
  • col('col').ilike('%text%')     - Case-insensitive like
  • length(col('col')) > n         - String length

STRING FILTERS:
  • df.filter("col > val")         - SQL string
  • spark.sql("SELECT ... WHERE")  - Full SQL query

ROW SELECTION:
  • df.limit(n)                    - First N rows (DataFrame)
  • df.take(n)                     - First N rows (list, action)
  • df.first()                     - First row (action)

RENAME:
  • df.withColumnRenamed(old, new) - Rename one column
  • df.select(col(...).alias(...)) - Rename in select

OTHER:
  • df.select().distinct()         - Remove duplicates
  • df.columns                     - List all columns
"""
print(summary)

spark.stop()
print("\n✓ All examples executed successfully!")
