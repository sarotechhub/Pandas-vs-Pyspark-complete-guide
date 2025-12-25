"""
PYSPARK: UDF (User Defined Functions)
═════════════════════════════════════

This module demonstrates how to:
1. Create and use UDFs
2. Different UDF types (Python, SQL)
3. Performance considerations
4. Pandas UDF for better performance
5. Best practices and warnings
"""

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.functions import col, udf, regexp_replace, upper
from pyspark.sql.types import StringType, DoubleType, IntegerType
import time

# Initialize Spark Session
spark = SparkSession.builder \
    .appName("PySpark UDF") \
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
print("UDF IN PYSPARK")
print("=" * 80)
df.show(5)

# ============================================================================
# 1. SIMPLE PYTHON UDF
# ============================================================================

print("\n" + "=" * 80)
print("1. SIMPLE PYTHON UDF")
print("=" * 80)

# Define UDF
@udf(returnType=StringType())
def categorize_salary(salary):
    if salary >= 85000:
        return 'Executive'
    elif salary >= 70000:
        return 'Senior'
    else:
        return 'Junior'

# Use UDF
print("\n✓ Apply UDF to Column:")
result = df.withColumn('salary_category', categorize_salary(col('salary')))
result.select('name', 'salary', 'salary_category').show(5)

# ============================================================================
# 2. UDF WITH MULTIPLE PARAMETERS
# ============================================================================

print("\n" + "=" * 80)
print("2. UDF WITH MULTIPLE PARAMETERS")
print("=" * 80)

# UDF with multiple inputs
@udf(returnType=DoubleType())
def calculate_total_comp(salary, bonus):
    return salary + bonus

print("\n✓ UDF with Multiple Parameters:")
result = df.withColumn(
    'total_comp',
    calculate_total_comp(col('salary'), col('bonus'))
)
result.select('name', 'salary', 'bonus', 'total_comp').show(5)

# ============================================================================
# 3. UDF RETURNING DIFFERENT TYPES
# ============================================================================

print("\n" + "=" * 80)
print("3. UDF RETURNING DIFFERENT TYPES")
print("=" * 80)

# Return double
@udf(returnType=DoubleType())
def bonus_percentage(salary, bonus):
    return (bonus / salary) * 100

print("\n✓ UDF Returning Double:")
result = df.withColumn(
    'bonus_pct',
    bonus_percentage(col('salary'), col('bonus'))
)
result.select('name', 'bonus_pct').show(5)

# ============================================================================
# 4. COMPLEX PYTHON UDF
# ============================================================================

print("\n" + "=" * 80)
print("4. COMPLEX PYTHON UDF")
print("=" * 80)

# Complex logic
@udf(returnType=StringType())
def classify_employee(salary, age):
    if salary > 80000 and age > 30:
        return 'Senior Expert'
    elif salary > 70000:
        return 'Senior'
    elif age < 30:
        return 'Junior-Young'
    else:
        return 'Junior'

print("\n✓ Complex UDF with Multiple Conditions:")
result = df.withColumn(
    'classification',
    classify_employee(col('salary'), col('age'))
)
result.select('name', 'salary', 'age', 'classification').show(8)

# ============================================================================
# 5. SQL UDF (MUCH FASTER)
# ============================================================================

print("\n" + "=" * 80)
print("5. SQL UDF (RECOMMENDED)")
print("=" * 80)

# Register SQL UDF (built-in functions compile to SQL)
print("\n✓ Use Built-in Functions (SQL-optimized):")
result = df.select(
    'name',
    'salary',
    F.when(col('salary') >= 85000, 'Executive')
    .when(col('salary') >= 70000, 'Senior')
    .otherwise('Junior')
    .alias('category')
)
result.show(5)

# ============================================================================
# 6. REGISTERING UDF FOR SQL
# ============================================================================

print("\n" + "=" * 80)
print("6. REGISTER UDF FOR SQL")
print("=" * 80)

# Register UDF globally
spark.udf.register(
    'categorize_salary_sql',
    categorize_salary,
    StringType()
)

# Use in SQL
df.createOrReplaceTempView("employees")
print("\n✓ Use UDF in SQL Query:")
result = spark.sql("""
    SELECT name, salary, categorize_salary_sql(salary) as category
    FROM employees
    LIMIT 5
""")
result.show()

# ============================================================================
# 7. PANDAS UDF (BETTER PERFORMANCE)
# ============================================================================

print("\n" + "=" * 80)
print("7. PANDAS UDF (VECTORIZED, FASTER)")
print("=" * 80)

import pandas as pd

# Helper function for salary categorization
def _categorize_salary_value(salary):
    if salary >= 85000:
        return 'Executive'
    elif salary >= 70000:
        return 'Senior'
    else:
        return 'Junior'

# Pandas UDF - processes batches of data
@F.pandas_udf(StringType())
def categorize_salary_pandas(s: pd.Series) -> pd.Series:
    return s.apply(_categorize_salary_value)

print("\n✓ Pandas UDF (Vectorized):")
result = df.withColumn(
    'salary_category',
    categorize_salary_pandas(col('salary'))
)
result.select('name', 'salary', 'salary_category').show(5)

# ============================================================================
# 8. PERFORMANCE COMPARISON
# ============================================================================

print("\n" + "=" * 80)
print("8. PERFORMANCE: Python UDF vs Pandas UDF vs Built-in")
print("=" * 80)

# Create larger dataset
large_df = df.select('*').union(df).union(df).union(df).union(df)

# Method 1: Python UDF (SLOW)
print("\n✓ Timing Python UDF...")
start = time.time()
result_python = large_df.withColumn('category', categorize_salary(col('salary'))).count()
python_time = time.time() - start

# Method 2: Pandas UDF (FAST)
print("✓ Timing Pandas UDF...")
start = time.time()
result_pandas = large_df.withColumn('category', categorize_salary_pandas(col('salary'))).count()
pandas_time = time.time() - start

# Method 3: Built-in Functions (FASTEST)
print("✓ Timing Built-in Functions...")
start = time.time()
result_builtin = large_df.withColumn(
    'category',
    F.when(col('salary') >= 85000, 'Executive')
    .when(col('salary') >= 70000, 'Senior')
    .otherwise('Junior')
).count()
builtin_time = time.time() - start

print(f"\n✓ Results ({large_df.count()} rows):")
print(f"  Python UDF:    {python_time:.4f} seconds")
print(f"  Pandas UDF:    {pandas_time:.4f} seconds ({python_time/pandas_time:.1f}x faster)")
print(f"  Built-in:      {builtin_time:.4f} seconds ({python_time/builtin_time:.1f}x faster)")

# ============================================================================
# 9. WHEN TO USE UDF
# ============================================================================

print("\n" + "=" * 80)
print("9. BEST PRACTICES")
print("=" * 80)

summary = """
✓ PREFER BUILT-IN FUNCTIONS:
  - 100-1000x faster than Python UDF
  - Optimized by Spark SQL engine
  - Can be optimized at compile time

✓ USE PANDAS UDF IF:
  - Need custom logic
  - Built-in functions insufficient
  - Performance critical

✗ AVOID PYTHON UDF WHEN:
  - Can use built-in functions
  - Performance is critical
  - Processing large datasets

EXAMPLES:

# SLOW - Python UDF
@udf(StringType())
def upper_udf(s):
    return s.upper()
df.withColumn('name_upper', upper_udf(col('name')))

# FAST - Built-in
df.withColumn('name_upper', upper(col('name')))

# GOOD - Pandas UDF (necessary)
@pandas_udf(StringType())
def complex_logic(s: pd.Series) -> pd.Series:
    return s.apply(custom_function)
"""
print(summary)

# ============================================================================
# 10. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("10. KEY PYSPARK UDF APIS")
print("=" * 80)

summary = """
PYTHON UDF:
  • @udf(returnType=...)           - Decorator syntax
  • udf(func, returnType)          - Function syntax
  • Slow - use only when necessary

PANDAS UDF:
  • @pandas_udf(returnType)        - Vectorized UDF
  • Processes batches of rows
  - Much faster than Python UDF

REGISTERING:
  • spark.udf.register(name, func, type) - Register UDF
  • Use in SQL: spark.sql(...)

TYPES:
  • StringType(), IntegerType()    - Return types
  • DoubleType(), BooleanType()    - Numeric types

PERFORMANCE:
  • Built-in > Pandas UDF > Python UDF
  • Use built-in when possible
  • Use Pandas UDF for complex logic

ALTERNATIVES TO UDF:
  • F.when().otherwise()           - Conditional
  • F.upper(), F.substring()       - String functions
  • F.concat(), F.coalesce()       - Data manipulation
  • SQL expressions                - Custom logic
"""
print(summary)

spark.stop()
print("\n✓ All UDF examples executed successfully!")
