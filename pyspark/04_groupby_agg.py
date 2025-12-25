"""
PYSPARK: GroupBy & Aggregations
════════════════════════════════

This module demonstrates how to:
1. GroupBy single and multiple columns
2. Aggregate with various functions
3. Named aggregations (agg with alias)
4. Filter after aggregation (having)
5. Multiple aggregations on different columns

Key Differences from Pandas:
- PySpark uses .groupBy() (camelCase)
- Aggregations are lazy until action
- Named agg uses .alias()
- Multiple functions with .agg()
- Use .having() for filtering groups
"""

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.functions import (
    col, count, sum as spark_sum, avg, min as spark_min, 
    max as spark_max, stddev, variance, first, last, 
    collect_list, approx_count_distinct, when
)

# Initialize Spark Session
spark = SparkSession.builder \
    .appName("PySpark GroupBy & Aggregations") \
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
# 1. GROUPBY SINGLE COLUMN
# ============================================================================

print("\n" + "=" * 80)
print("1. GROUPBY SINGLE COLUMN")
print("=" * 80)

# Count by department
print("\n✓ Count by Department:")
result = df.groupBy('department').count()
result.show()

# Average salary by department
print("\n✓ Average Salary by Department:")
result = df.groupBy('department').agg(avg('salary').alias('avg_salary'))
result.show()

# Multiple aggregations
print("\n✓ Sum, Min, Max Salary by Department:")
result = (df
    .groupBy('department')
    .agg(
        spark_sum('salary').alias('total_salary'),
        spark_min('salary').alias('min_salary'),
        spark_max('salary').alias('max_salary'),
        avg('salary').alias('avg_salary')
    )
)
result.show()

# ============================================================================
# 2. GROUPBY MULTIPLE COLUMNS
# ============================================================================

print("\n" + "=" * 80)
print("2. GROUPBY MULTIPLE COLUMNS")
print("=" * 80)

# Create age_group column for demo
df_grouped = df.withColumn(
    'age_group',
    when(col('age') < 30, '20-30')
    .when(col('age') < 40, '30-40')
    .otherwise('40+')
)

# GroupBy multiple columns
print("\n✓ Count by Department and Age Group:")
result = df_grouped.groupBy('department', 'age_group').count()
result.show()

# GroupBy with aggregation
print("\n✓ Average Salary by Department and Age Group:")
result = (df_grouped
    .groupBy('department', 'age_group')
    .agg(avg('salary').alias('avg_salary'))
)
result.show()

# ============================================================================
# 3. AGGREGATION FUNCTIONS
# ============================================================================

print("\n" + "=" * 80)
print("3. AGGREGATION FUNCTIONS")
print("=" * 80)

# Multiple functions on single column
print("\n✓ Multiple Functions on Salary:")
result = (df
    .groupBy('department')
    .agg(
        count('salary').alias('count'),
        spark_sum('salary').alias('total'),
        avg('salary').alias('average'),
        spark_min('salary').alias('minimum'),
        spark_max('salary').alias('maximum'),
        stddev('salary').alias('std_dev')
    )
)
result.show()

# ============================================================================
# 4. MULTIPLE AGGREGATIONS ON DIFFERENT COLUMNS
# ============================================================================

print("\n" + "=" * 80)
print("4. MULTIPLE AGGREGATIONS ON DIFFERENT COLUMNS")
print("=" * 80)

# Different functions on different columns
print("\n✓ Different Aggregations per Column:")
result = (df
    .groupBy('department')
    .agg(
        avg('salary').alias('avg_salary'),
        spark_sum('salary').alias('total_salary'),
        spark_sum('bonus').alias('total_bonus'),
        avg('age').alias('avg_age'),
        count('employee_id').alias('employee_count'),
        spark_max('bonus').alias('max_bonus')
    )
)
result.show()

# ============================================================================
# 5. NAMED AGGREGATIONS
# ============================================================================

print("\n" + "=" * 80)
print("5. NAMED AGGREGATIONS WITH ALIAS")
print("=" * 80)

# Named aggregations (using .alias())
print("\n✓ Named Aggregations (readable names):")
result = (df
    .groupBy('department')
    .agg(
        avg('salary').alias('avg_salary'),
        spark_sum('salary').alias('total_salary'),
        count('*').alias('emp_count'),
        spark_max('bonus').alias('max_bonus'),
        avg('age').alias('avg_age')
    )
)
result.show()

# ============================================================================
# 6. FILTER AFTER AGGREGATION (HAVING)
# ============================================================================

print("\n" + "=" * 80)
print("6. FILTER AFTER AGGREGATION (HAVING)")
print("=" * 80)

# Using having() to filter groups
print("\n✓ Departments with Average Salary > 70000:")
result = (df
    .groupBy('department')
    .agg(avg('salary').alias('avg_salary'))
    .filter(col('avg_salary') > 70000)
)
result.show()

# Multiple conditions in having
print("\n✓ Departments with Avg Salary > 70k AND Count > 1:")
result = (df_grouped
    .groupBy('department')
    .agg(
        avg('salary').alias('avg_salary'),
        count('*').alias('emp_count')
    )
    .filter((col('avg_salary') > 70000) & (col('emp_count') > 1))
)
result.show()

# ============================================================================
# 7. AGGREGATIONS WITH COLLECT (Array Functions)
# ============================================================================

print("\n" + "=" * 80)
print("7. COLLECT FUNCTIONS")
print("=" * 80)

# Collect list of values
print("\n✓ List of Employee Names by Department:")
result = (df
    .groupBy('department')
    .agg(
        collect_list('name').alias('employees'),
        count('*').alias('count')
    )
)
result.show(truncate=False)

# First and last values
print("\n✓ First and Last Hire Dates by Department:")
result = (df
    .groupBy('department')
    .agg(
        first('hire_date').alias('first_hire'),
        last('hire_date').alias('last_hire')
    )
)
result.show()

# ============================================================================
# 8. DISTINCT COUNT
# ============================================================================

print("\n" + "=" * 80)
print("8. DISTINCT/APPROXIMATE COUNT")
print("=" * 80)

# Count distinct values
print("\n✓ Distinct Locations by Department:")
result = (df
    .groupBy('department')
    .agg(
        approx_count_distinct('location').alias('distinct_locations'),
        count('*').alias('total_employees')
    )
)
result.show()

# ============================================================================
# 9. GROUP WITHOUT GROUPBY (Global Aggregation)
# ============================================================================

print("\n" + "=" * 80)
print("9. GLOBAL AGGREGATION (No GroupBy)")
print("=" * 80)

# Aggregate entire dataset
print("\n✓ Overall Statistics:")
result = df.agg(
    avg('salary').alias('avg_salary'),
    spark_sum('salary').alias('total_salary'),
    count('*').alias('total_employees'),
    spark_max('salary').alias('max_salary'),
    spark_min('salary').alias('min_salary'),
    avg('age').alias('avg_age')
)
result.show()

# ============================================================================
# 10. MULTIPLE GROUPBY COLUMNS WITH FILTERING
# ============================================================================

print("\n" + "=" * 80)
print("10. MULTIPLE GROUPBY WITH FILTERING")
print("=" * 80)

# GroupBy multiple columns with multiple aggs
print("\n✓ Department + Age Group with Multiple Metrics:")
result = (df_grouped
    .groupBy('department', 'age_group')
    .agg(
        count('*').alias('count'),
        avg('salary').alias('avg_salary'),
        spark_sum('bonus').alias('total_bonus')
    )
    .orderBy('department', 'age_group')
)
result.show()

# ============================================================================
# 11. USING SQL FOR COMPLEX GROUPBY
# ============================================================================

print("\n" + "=" * 80)
print("11. SQL-STYLE GROUPBY")
print("=" * 80)

# Create temp view and use SQL
df.createOrReplaceTempView("employees")

print("\n✓ SQL GroupBy Query:")
result = spark.sql("""
    SELECT 
        department,
        COUNT(*) as emp_count,
        AVG(salary) as avg_salary,
        SUM(bonus) as total_bonus,
        MIN(salary) as min_salary,
        MAX(salary) as max_salary
    FROM employees
    GROUP BY department
    ORDER BY avg_salary DESC
""")
result.show()

# ============================================================================
# 12. COMPLEX AGGREGATION EXAMPLE
# ============================================================================

print("\n" + "=" * 80)
print("12. COMPLEX AGGREGATION")
print("=" * 80)

print("\n✓ Comprehensive Department Analysis:")
result = (df
    .groupBy('department')
    .agg(
        count('*').alias('total_employees'),
        count('employee_id').alias('employee_count'),
        avg('salary').alias('avg_salary'),
        spark_sum('salary').alias('total_salary'),
        spark_sum('bonus').alias('total_bonus'),
        spark_max('salary').alias('highest_salary'),
        spark_min('salary').alias('lowest_salary'),
        stddev('salary').alias('salary_stddev'),
        avg('age').alias('avg_age'),
        spark_max('age').alias('max_age'),
        spark_min('age').alias('min_age')
    )
    .orderBy('total_salary', ascending=False)
)
result.show()

# ============================================================================
# 13. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("13. KEY PYSPARK GROUPBY & AGGREGATION APIS")
print("=" * 80)

summary = """
GROUPBY BASICS:
  • df.groupBy('col')              - Group by single column
  • df.groupBy('col1', 'col2')     - Group by multiple columns
  • .count()                       - Count rows per group

AGGREGATION FUNCTIONS:
  • count('col') or count('*')     - Count rows
  • sum(col) / spark_sum(col)      - Sum values
  • avg(col)                       - Average
  • min(col) / spark_min(col)      - Minimum
  • max(col) / spark_max(col)      - Maximum
  • stddev(col)                    - Standard deviation
  • variance(col)                  - Variance
  • first(col)                     - First value
  • last(col)                      - Last value

COLLECTIONS:
  • collect_list(col)              - Collect as list
  • collect_set(col)               - Collect as set

DISTINCT:
  • approx_count_distinct(col)     - Approx distinct count
  • countDistinct(col)             - Exact distinct count

NAMING RESULTS:
  • agg_func.alias('name')         - Give name to result
  • .agg(
        sum('col').alias('total'),
        avg('col').alias('average')
    )

FILTERING:
  • .filter(condition)             - Filter before groupby
  • .having(condition)             - Filter groups
  • (not available, use filter)

ORDERING:
  • .orderBy('col', ascending=True) - Sort results

SQL:
  • df.createOrReplaceTempView(v) - Create view for SQL
  • spark.sql("SELECT ... GROUP BY") - SQL queries

ADVANCED:
  • .groupBy().agg(agg1, agg2)     - Multiple aggregations
  • Global agg: df.agg(...)        - Aggregate all data
"""
print(summary)

spark.stop()
print("\n✓ All groupby operations executed successfully!")
