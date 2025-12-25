"""
PYSPARK: Missing Values & Duplicates
════════════════════════════════════

This module demonstrates how to:
1. Detect null values (isnull, notnull)
2. Handle null values (fillna, drop)
3. Fill with different strategies
4. Identify and remove duplicates
"""

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.functions import (
    col, isnull, isnan, when, coalesce,
    count, sum as spark_sum
)

# Initialize Spark Session
spark = SparkSession.builder \
    .appName("PySpark Missing Values & Duplicates") \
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

# Create data with nulls for demo
from pyspark.sql.types import StructType, StructField, IntegerType, StringType, DoubleType

df_missing = spark.createDataFrame([
    (1001, 'Alice Johnson', 'Engineering', 85000.0, '2020-01-15', 5000.0, 28, 'alice.johnson@company.com', 'New York'),
    (1002, 'Bob Smith', 'Sales', 65000.0, '2019-06-20', None, 35, 'bob.smith@company.com', 'Los Angeles'),
    (1003, 'Carol White', 'Engineering', 90000.0, '2018-03-10', 7000.0, None, 'carol.white@company.com', 'New York'),
    (1004, 'David Brown', 'Marketing', 60000.0, '2021-02-01', 4000.0, 26, 'david.brown@company.com', None),
    (1005, 'Emma Davis', 'Sales', 68000.0, '2020-11-15', None, 29, 'emma.davis@company.com', 'Houston'),
    (1006, 'Frank Miller', 'Engineering', 88000.0, '2019-09-25', 6500.0, 33, 'frank.miller@company.com', 'New York'),
    (1007, 'Grace Lee', 'HR', 55000.0, '2017-05-12', None, 40, 'grace.lee@company.com', 'Los Angeles'),
], [
    'employee_id', 'name', 'department', 'salary', 'hire_date',
    'bonus', 'age', 'email', 'location'
])

print("=" * 80)
print("DATA WITH MISSING VALUES (None/NULL)")
print("=" * 80)
df_missing.show()

# ============================================================================
# 1. DETECT NULL VALUES
# ============================================================================

print("\n" + "=" * 80)
print("1. DETECT NULL VALUES")
print("=" * 80)

# Check for null in each column
print("\n✓ Count NULL Values per Column:")
result = df_missing.select([
    (spark_sum(when(isnull(col(c)), 1).otherwise(0))).alias(c) 
    for c in df_missing.columns
])
result.show()

# Filter for null values
print("\n✓ Filter Rows with NULL in 'bonus':")
result = df_missing.filter(col('bonus').isNull())
result.show()

# Filter for non-null
print("\n✓ Filter Rows with NON-NULL 'bonus':")
result = df_missing.filter(col('bonus').isNotNull())
result.show()

# Count null and non-null
print("\n✓ Count NULL and Non-NULL:")
result = df_missing.agg(
    count(when(col('bonus').isNull(), 1)).alias('null_count'),
    count(when(col('bonus').isNotNull(), 1)).alias('non_null_count')
)
result.show()

# ============================================================================
# 2. DROP NULL VALUES
# ============================================================================

print("\n" + "=" * 80)
print("2. DROP NULL VALUES")
print("=" * 80)

# Drop rows with ANY null
print("\n✓ dropna(how='any') - Remove Rows with ANY NULL:")
result = df_missing.dropna(how='any')
print(f"Original rows: {df_missing.count()}, After dropna: {result.count()}")

# Drop rows with all null
print("\n✓ dropna(how='all') - Remove if ALL NULL:")
result = df_missing.dropna(how='all')
print(f"Rows after dropna(how='all'): {result.count()}")

# Drop null in specific column
print("\n✓ dropna() on Specific Column 'bonus':")
result = df_missing.dropna(subset=['bonus'])
print(f"Original: {df_missing.count()}, After dropna: {result.count()}")

# Drop null in multiple columns
print("\n✓ dropna() on Multiple Columns:")
result = df_missing.dropna(subset=['bonus', 'age'])
print(f"Rows removed: {df_missing.count() - result.count()}")

# ============================================================================
# 3. FILL NULL VALUES WITH CONSTANTS
# ============================================================================

print("\n" + "=" * 80)
print("3. FILL NULL WITH CONSTANTS")
print("=" * 80)

# Fill with single value
print("\n✓ Fill bonus NULL with 0:")
result = df_missing.fillna({'bonus': 0.0})
result.select('name', 'bonus').show(7)

# Fill multiple columns
print("\n✓ Fill Multiple Columns:")
result = df_missing.fillna({
    'bonus': 0.0,
    'age': 30,
    'location': 'Unknown'
})
result.select('name', 'bonus', 'age', 'location').show(7)

# ============================================================================
# 4. FILL NULL WITH EXPRESSIONS (Mean, etc.)
# ============================================================================

print("\n" + "=" * 80)
print("4. FILL NULL WITH STATISTICS")
print("=" * 80)

# Calculate mean and fill
print("\n✓ Fill age NULL with Mean Age:")
avg_age = df_missing.agg(F.avg('age')).collect()[0][0]
print(f"Average age: {avg_age:.2f}")

result = df_missing.fillna({'age': avg_age})
result.select('name', 'age').show(7)

# Fill with column expressions
print("\n✓ Fill bonus NULL with Median:")
median_bonus = df_missing.agg(F.percentile_approx('bonus', 0.5)).collect()[0][0]
result = df_missing.fillna({'bonus': median_bonus})
result.select('name', 'bonus').show(7)

# ============================================================================
# 5. COALESCE (Fill with first non-null)
# ============================================================================

print("\n" + "=" * 80)
print("5. COALESCE (First Non-NULL Value)")
print("=" * 80)

# Create two columns with different nulls
df_coalesce = spark.createDataFrame([
    ('Alice', 5000.0, None),
    ('Bob', None, 6000.0),
    ('Carol', None, None),
], ['name', 'bonus1', 'bonus2'])

print("\n✓ Before coalesce:")
df_coalesce.show()

# Use coalesce
print("\n✓ After coalesce (first non-null):")
result = df_coalesce.select(
    'name',
    coalesce(col('bonus1'), col('bonus2'), F.lit(0)).alias('final_bonus')
)
result.show()

# ============================================================================
# 6. DETECT DUPLICATES
# ============================================================================

print("\n" + "=" * 80)
print("6. DETECT DUPLICATES")
print("=" * 80)

# Create data with duplicates
df_dup = spark.createDataFrame([
    (1001, 'Alice Johnson', 'Engineering', 85000.0),
    (1002, 'Bob Smith', 'Sales', 65000.0),
    (1001, 'Alice Johnson', 'Engineering', 85000.0),
    (1003, 'Carol White', 'Engineering', 90000.0),
    (1002, 'Bob Smith', 'Sales', 65000.0),
], ['employee_id', 'name', 'department', 'salary'])

print("\n✓ Original Data with Duplicates:")
df_dup.show()

# Count duplicates
print("\n✓ Count Total Duplicates:")
total_rows = df_dup.count()
distinct_rows = df_dup.distinct().count()
duplicates = total_rows - distinct_rows
print(f"Total rows: {total_rows}, Distinct: {distinct_rows}, Duplicates: {duplicates}")

# ============================================================================
# 7. DROP DUPLICATES
# ============================================================================

print("\n" + "=" * 80)
print("7. DROP DUPLICATES")
print("=" * 80)

# Remove all duplicates
print("\n✓ dropDuplicates (all columns):")
result = df_dup.dropDuplicates()
result.show()

# Drop duplicates on specific column
print("\n✓ dropDuplicates(['employee_id']):")
result = df_dup.dropDuplicates(['employee_id'])
result.show()

# Drop duplicates on multiple columns
print("\n✓ dropDuplicates(['employee_id', 'name']):")
result = df_dup.dropDuplicates(['employee_id', 'name'])
result.show()

# ============================================================================
# 8. DISTINCT (Another way to remove duplicates)
# ============================================================================

print("\n" + "=" * 80)
print("8. DISTINCT")
print("=" * 80)

print("\n✓ distinct() - Remove Duplicate Rows:")
result = df_dup.distinct()
result.show()

# Distinct on select columns (project then distinct)
print("\n✓ Distinct Departments:")
result = df_dup.select('department').distinct()
result.show()

# ============================================================================
# 9. HANDLE NULLS & DUPLICATES TOGETHER
# ============================================================================

print("\n" + "=" * 80)
print("9. COMPLETE DATA CLEANING")
print("=" * 80)

# Combine operations
print("\n✓ Clean Data: Fill NULL, Then Remove Duplicates:")
print(f"Original rows: {df_missing.count()}")

# Fill nulls
df_clean = df_missing.fillna({'bonus': 0.0, 'age': 30, 'location': 'Unknown'})
print(f"After fillna: {df_clean.count()}")

# Remove duplicates
df_clean = df_clean.dropDuplicates()
print(f"After dropDuplicates: {df_clean.count()}")

# ============================================================================
# 10. SQL OPERATIONS FOR NULL & DUPLICATES
# ============================================================================

print("\n" + "=" * 80)
print("10. SQL NULL & DUPLICATE OPERATIONS")
print("=" * 80)

df_missing.createOrReplaceTempView("employees")

print("\n✓ SQL - Count NULL per Column:")
result = spark.sql("""
    SELECT 
        SUM(CASE WHEN bonus IS NULL THEN 1 ELSE 0 END) as null_bonus,
        SUM(CASE WHEN age IS NULL THEN 1 ELSE 0 END) as null_age,
        SUM(CASE WHEN location IS NULL THEN 1 ELSE 0 END) as null_location
    FROM employees
""")
result.show()

print("\n✓ SQL - Remove NULL Rows:")
result = spark.sql("""
    SELECT * FROM employees
    WHERE bonus IS NOT NULL AND age IS NOT NULL
""")
print(f"Rows after filtering NULLs: {result.count()}")

# ============================================================================
# 11. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("11. KEY PYSPARK NULL & DUPLICATES APIS")
print("=" * 80)

summary = """
DETECT NULL:
  • col('col').isNull()            - Check for NULL
  • col('col').isNotNull()         - Check for non-NULL
  • isnull(col('col'))             - Check NULL (function)
  • when(col.isNull(), 1)          - Conditional count

COUNT NULL:
  • .filter(col('col').isNull())   - Filter NULL rows
  • sum(when(...).otherwise(0))    - Count NULLs

DROP NULL:
  • df.dropna(how='any')           - Remove rows with ANY null
  • df.dropna(how='all')           - Remove if ALL null
  • df.dropna(subset=['col'])      - Drop null in column
  • df.filter(col.isNotNull())     - Filter non-null

FILL NULL:
  • df.fillna(value)               - Fill with constant
  • df.fillna({col: value})        - Fill multiple columns
  • fillna(avg_value)              - Fill with statistic
  • coalesce(col1, col2, default)  - First non-null

DETECT DUPLICATES:
  • df.distinct()                  - Get unique rows
  • df.count() vs distinct()       - Count difference
  • dropDuplicates()               - Remove duplicates

DROP DUPLICATES:
  • df.dropDuplicates()            - All columns
  • df.dropDuplicates([cols])      - Specific columns
  • df.distinct()                  - Also removes duplicates

COUNTING:
  • count(when(cond, 1))           - Count matches
  • percentile_approx(col, 0.5)    - Median
  • avg(col)                       - Mean

SQL:
  • IS NULL / IS NOT NULL          - Check nulls
  • COALESCE(col1, col2)           - First non-null
  • DISTINCT                       - Unique rows
"""
print(summary)

spark.stop()
print("\n✓ All null and duplicates operations executed successfully!")
