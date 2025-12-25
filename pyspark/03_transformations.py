"""
PYSPARK: Transformations
═════════════════════════

This module demonstrates how to:
1. Add and modify columns with withColumn()
2. Type casting with cast()
3. Conditional logic with when-otherwise
4. String operations
5. Mathematical operations
6. Explode for expanding arrays
7. User Defined Functions (UDFs)

Key Differences from Pandas:
- PySpark uses withColumn() instead of assign()
- when-otherwise replaces np.where()
- All operations are lazy until action
- UDFs are slower than built-in functions
- Must import functions: F, col, when, etc.
"""

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.functions import (
    col, when, concat_ws, upper, lower, substring, 
    length, regexp_replace, split, explode, abs,
    round as spark_round, log, sqrt, rank, row_number,
    cast, to_timestamp, coalesce
)
from pyspark.sql.types import IntegerType, StringType, DoubleType

# Initialize Spark Session
spark = SparkSession.builder \
    .appName("PySpark Transformations") \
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
df.show(3)

# ============================================================================
# 1. CREATE NEW COLUMNS WITH withColumn()
# ============================================================================

print("\n" + "=" * 80)
print("1. CREATE NEW COLUMNS WITH withColumn()")
print("=" * 80)

# Add single column
print("\n✓ Add Single Column (total_comp):")
df_new = df.withColumn('total_comp', col('salary') + col('bonus'))
df_new.select('name', 'salary', 'bonus', 'total_comp').show(3)

# Add multiple columns (chained)
print("\n✓ Add Multiple Columns (chained):")
df_new = (df
    .withColumn('total_comp', col('salary') + col('bonus'))
    .withColumn('salary_doubled', col('salary') * 2)
    .withColumn('name_upper', upper(col('name')))
)
df_new.select('name', 'total_comp', 'salary_doubled', 'name_upper').show(3)

# ============================================================================
# 2. TYPE CASTING
# ============================================================================

print("\n" + "=" * 80)
print("2. TYPE CASTING")
print("=" * 80)

# Cast to integer
print("\n✓ Cast salary to IntegerType:")
df_new = df.withColumn('salary_int', col('salary').cast(IntegerType()))
df_new.printSchema()

# Cast using cast() with string
print("\n✓ Cast with String Type:")
df_new = df.withColumn('salary_str', col('salary').cast('string'))
df_new.select('salary', 'salary_str').show(2)

# Cast employee_id to string
print("\n✓ Cast employee_id to String:")
df_new = df.withColumn('emp_id_str', col('employee_id').cast('string'))
df_new.select('employee_id', 'emp_id_str').show(2)

# ============================================================================
# 3. CONDITIONAL LOGIC WITH when-otherwise
# ============================================================================

print("\n" + "=" * 80)
print("3. CONDITIONAL LOGIC (when-otherwise)")
print("=" * 80)

# Simple condition
print("\n✓ Simple Condition (high earner):")
df_new = df.withColumn(
    'high_earner',
    when(col('salary') >= 70000, 'Yes').otherwise('No')
)
df_new.select('name', 'salary', 'high_earner').show(5)

# Nested conditions
print("\n✓ Nested Conditions (salary bracket):")
df_new = df.withColumn(
    'salary_bracket',
    when(col('salary') >= 85000, 'Executive')
    .when(col('salary') >= 70000, 'Senior')
    .otherwise('Junior')
)
df_new.select('name', 'salary', 'salary_bracket').show(5)

# Multiple conditions with AND
print("\n✓ Multiple Conditions (AND):")
df_new = df.withColumn(
    'experience_level',
    when((col('age') >= 35) & (col('salary') > 75000), 'Senior Expert')
    .otherwise('Other')
)
df_new.select('name', 'age', 'salary', 'experience_level').show(5)

# Multiple conditions with OR
print("\n✓ Multiple Conditions (OR):")
df_new = df.withColumn(
    'target_for_raise',
    when((col('salary') > 80000) | (col('age') < 30), True)
    .otherwise(False)
)
df_new.select('name', 'age', 'salary', 'target_for_raise').show(5)

# ============================================================================
# 4. STRING OPERATIONS
# ============================================================================

print("\n" + "=" * 80)
print("4. STRING OPERATIONS")
print("=" * 80)

# Uppercase
print("\n✓ Uppercase:")
df_new = df.withColumn('name_upper', upper(col('name')))
df_new.select('name', 'name_upper').show(3)

# Lowercase
print("\n✓ Lowercase:")
df_new = df.withColumn('name_lower', lower(col('name')))
df_new.select('name', 'name_lower').show(3)

# Substring
print("\n✓ Substring (first 4 characters):")
df_new = df.withColumn('name_short', substring(col('name'), 1, 4))
df_new.select('name', 'name_short').show(3)

# String length
print("\n✓ String Length:")
df_new = df.withColumn('name_length', length(col('name')))
df_new.select('name', 'name_length').show(3)

# String replace
print("\n✓ String Replace:")
df_new = df.withColumn(
    'email_clean',
    regexp_replace(col('email'), '@company.com', '')
)
df_new.select('email', 'email_clean').show(3)

# String concatenation
print("\n✓ String Concatenation (concat_ws):")
df_new = df.withColumn(
    'full_info',
    concat_ws(' - ', col('name'), col('department'), col('location'))
)
df_new.select('full_info').show(3)

# Contains (use in filter, not direct column)
print("\n✓ Filter: Email Contains 'alice':")
df.filter(col('email').like('%alice%')).show(3)

# Split string into array
print("\n✓ Split Email into Array:")
df_new = df.withColumn('email_parts', split(col('email'), '\\.'))
df_new.select('email', 'email_parts').show(2)

# ============================================================================
# 5. MATHEMATICAL OPERATIONS
# ============================================================================

print("\n" + "=" * 80)
print("5. MATHEMATICAL OPERATIONS")
print("=" * 80)

# Arithmetic
print("\n✓ Total Compensation:")
df_new = df.withColumn('total_comp', col('salary') + col('bonus'))
df_new.select('name', 'salary', 'bonus', 'total_comp').show(3)

# Percentage
print("\n✓ Bonus as Percentage of Salary:")
df_new = df.withColumn(
    'bonus_pct',
    spark_round((col('bonus') / col('salary') * 100), 2)
)
df_new.select('name', 'salary', 'bonus', 'bonus_pct').show(3)

# Power
print("\n✓ Salary Squared:")
df_new = df.withColumn('salary_squared', col('salary') ** 2)
df_new.select('name', 'salary', 'salary_squared').show(2)

# Square root
print("\n✓ Square Root of Age:")
df_new = df.withColumn('age_sqrt', sqrt(col('age')))
df_new.select('name', 'age', 'age_sqrt').show(3)

# Logarithm
print("\n✓ Log of Salary:")
df_new = df.withColumn('salary_log', log(col('salary')))
df_new.select('name', 'salary', 'salary_log').show(3)

# Absolute value
print("\n✓ Absolute Value:")
df_new = df.withColumn('bonus_abs', abs(col('bonus')))
df_new.select('bonus', 'bonus_abs').show(3)

# Rounding
print("\n✓ Round Salary to Nearest 1000:")
df_new = df.withColumn(
    'salary_rounded',
    spark_round(col('salary') / 1000, 0) * 1000
)
df_new.select('salary', 'salary_rounded').show(3)

# ============================================================================
# 6. EXPLODE (Expand Arrays to Rows)
# ============================================================================

print("\n" + "=" * 80)
print("6. EXPLODE")
print("=" * 80)

# Create a column with arrays
from pyspark.sql.functions import array, lit

df_skills = df.withColumn(
    'skills',
    when(col('department') == 'Engineering', array(lit('Python'), lit('SQL'), lit('Spark')))
    .when(col('department') == 'Sales', array(lit('Sales'), lit('Negotiation')))
    .when(col('department') == 'Marketing', array(lit('Marketing'), lit('Content')))
    .otherwise(array(lit('General')))
)

print("\n✓ Before Explode:")
df_skills.select('name', 'department', 'skills').show(5, truncate=False)

# Explode
df_exploded = df_skills.select('name', 'department', explode('skills').alias('skill'))
print("\n✓ After Explode:")
df_exploded.show(10)

# ============================================================================
# 7. COALESCE (Handle NULL values)
# ============================================================================

print("\n" + "=" * 80)
print("7. COALESCE (Handle NULL)")
print("=" * 80)

# Create data with NULLs
from pyspark.sql.functions import lit as spark_lit

df_null = df.withColumn(
    'description',
    when(col('department') == 'Engineering', lit('Engineers'))
    .otherwise(None)
)

print("\n✓ Before Coalesce:")
df_null.select('name', 'department', 'description').show(5)

# Coalesce
df_coal = df_null.withColumn(
    'description',
    coalesce(col('description'), lit('No description'))
)
print("\n✓ After Coalesce:")
df_coal.select('name', 'department', 'description').show(5)

# ============================================================================
# 8. DATE OPERATIONS
# ============================================================================

print("\n" + "=" * 80)
print("8. DATE OPERATIONS")
print("=" * 80)

# Convert string to timestamp
print("\n✓ Date Column (already parsed in read):")
df.select('hire_date').show(3)

# Extract parts from date
from pyspark.sql.functions import year, month, day, dayofyear

df_date = df.withColumn(
    'hire_year', year(col('hire_date'))
).withColumn(
    'hire_month', month(col('hire_date'))
).withColumn(
    'hire_day', day(col('hire_date'))
)

print("\n✓ Extract Date Parts:")
df_date.select('name', 'hire_date', 'hire_year', 'hire_month', 'hire_day').show(3)

# ============================================================================
# 9. MULTIPLE TRANSFORMATIONS (CHAINED)
# ============================================================================

print("\n" + "=" * 80)
print("9. MULTIPLE TRANSFORMATIONS (CHAINED)")
print("=" * 80)

print("\n✓ Chained Transformations:")
df_transformed = (df
    .withColumn('total_comp', col('salary') + col('bonus'))
    .withColumn('bonus_pct', spark_round((col('bonus') / col('salary') * 100), 2))
    .withColumn('name_upper', upper(col('name')))
    .withColumn(
        'salary_bracket',
        when(col('salary') >= 85000, 'Executive')
        .when(col('salary') >= 70000, 'Senior')
        .otherwise('Junior')
    )
)

df_transformed.select(
    'name_upper', 'salary', 'total_comp', 'bonus_pct', 'salary_bracket'
).show(5, truncate=False)

# ============================================================================
# 10. WITH_COLUMN_RENAMED (TRANSFORM & RENAME)
# ============================================================================

print("\n" + "=" * 80)
print("10. withColumnRenamed (Transform & Rename)")
print("=" * 80)

df_new = (df
    .withColumn('comp_total', col('salary') + col('bonus'))
    .withColumnRenamed('name', 'full_name')
    .withColumnRenamed('salary', 'annual_salary')
)

print("\n✓ Renamed Columns:")
df_new.select('full_name', 'annual_salary', 'comp_total').show(3)

# ============================================================================
# 11. DROP COLUMN
# ============================================================================

print("\n" + "=" * 80)
print("11. DROP COLUMN")
print("=" * 80)

print("\n✓ Drop Email and Location Columns:")
df_new = df.drop('email', 'location')
print(f"Remaining columns: {df_new.columns}")

# ============================================================================
# 12. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("12. KEY PYSPARK TRANSFORMATION APIS")
print("=" * 80)

summary = """
CREATE/MODIFY COLUMNS:
  • df.withColumn(name, expr)      - Add/modify column
  • col('name') + col('bonus')     - Arithmetic expression
  • concat_ws(sep, col1, col2)     - Concatenate strings

TYPE CASTING:
  • col('col').cast(IntegerType())  - Cast to int
  • col('col').cast('string')       - Cast to string
  • col('col').cast('double')       - Cast to double

CONDITIONAL LOGIC:
  • when(cond, true_val)           - If condition
  • .when(cond, val)               - Additional condition
  • .otherwise(else_val)           - Else clause
  • (cond1) & (cond2)              - AND
  • (cond1) | (cond2)              - OR

STRING METHODS:
  • upper(col('col'))              - Uppercase
  • lower(col('col'))              - Lowercase
  • substring(col('col'), 1, n)    - Substring
  • length(col('col'))             - String length
  • regexp_replace(col, old, new)  - Replace text
  • concat_ws(sep, col1, col2)     - Concatenate
  • split(col('col'), delimiter)   - Split string
  • col('col').like('%pattern%')   - Pattern match

MATHEMATICAL:
  • col('col') + col('col2')       - Addition
  • col('col') * 2                 - Multiplication
  • col('col') / 2                 - Division
  • col('col') ** 2                - Power
  • sqrt(col('col'))               - Square root
  • log(col('col'))                - Natural logarithm
  • abs(col('col'))                - Absolute value
  • round(col('col'), decimals)    - Rounding

DATE OPERATIONS:
  • year(col('date'))              - Extract year
  • month(col('date'))             - Extract month
  • day(col('date'))               - Extract day
  • dayofyear(col('date'))         - Day of year

ARRAY OPERATIONS:
  • array(lit(val1), lit(val2))    - Create array
  • explode(col('array_col'))      - Expand to rows
  • split(col('col'), delim)       - Split string to array

OTHER:
  • coalesce(col1, col2, default)  - Handle NULL
  • df.drop('col')                 - Drop column
  • df.withColumnRenamed(old, new) - Rename column
"""
print(summary)

spark.stop()
print("\n✓ All transformations executed successfully!")
