"""
PYSPARK: Sorting & Window Functions
════════════════════════════════════

This module demonstrates how to:
1. Sort by single and multiple columns
2. Ranking and dense ranking using Window functions
3. Row numbers
4. Lag and lead using Window functions
5. Running totals and cumulative operations
6. Window specifications

Key Differences from Pandas:
- PySpark uses Window + over() for window functions
- orderBy() for sorting specifications
- Must import Window from pyspark.sql.window
- Partitions replace groupby in window context
"""

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.functions import (
    col, rank, dense_rank, row_number, lag, lead,
    sum as spark_sum, avg, min as spark_min, max as spark_max,
    percent_rank, ntile
)
from pyspark.sql.window import Window

# Initialize Spark Session
spark = SparkSession.builder \
    .appName("PySpark Sorting & Window Functions") \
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
# 1. SORTING
# ============================================================================

print("\n" + "=" * 80)
print("1. SORTING")
print("=" * 80)

# Sort single column ascending
print("\n✓ Sort by Salary Ascending:")
result = df.orderBy('salary')
result.select('name', 'salary').show(5)

# Sort descending
print("\n✓ Sort by Salary Descending:")
result = df.orderBy(col('salary').desc())
result.select('name', 'salary').show(5)

# Sort multiple columns
print("\n✓ Sort by Department Asc, then Salary Desc:")
result = df.orderBy('department', col('salary').desc())
result.select('name', 'department', 'salary').show(5)

# ============================================================================
# 2. WINDOW SPECIFICATION
# ============================================================================

print("\n" + "=" * 80)
print("2. WINDOW SPECIFICATION")
print("=" * 80)

# Window for ranking (ordered by salary)
print("\n✓ Window Specification (orderBy salary DESC):")
window_spec = Window.orderBy(col('salary').desc())
print("Window created for ranking operations")

# Window with partition and order
print("\n✓ Window with Partition and Order (department + salary):")
window_dept = Window.partitionBy('department').orderBy(col('salary').desc())
print("Window created for department-level operations")

# ============================================================================
# 3. RANK FUNCTIONS
# ============================================================================

print("\n" + "=" * 80)
print("3. RANK FUNCTIONS")
print("=" * 80)

# Rank (handles ties)
print("\n✓ Rank by Salary (1 = highest):")
window_rank = Window.orderBy(col('salary').desc())
result = df.withColumn('salary_rank', rank().over(window_rank))
result.select('name', 'salary', 'salary_rank').show(10)

# Dense rank (no gaps)
print("\n✓ Dense Rank (no gaps in ranking):")
result = df.withColumn(
    'salary_dense_rank',
    dense_rank().over(window_rank)
)
result.select('name', 'salary', 'salary_dense_rank').show(10)

# ============================================================================
# 4. RANKING BY GROUP
# ============================================================================

print("\n" + "=" * 80)
print("4. RANKING BY GROUP (PARTITION)")
print("=" * 80)

# Rank within department
print("\n✓ Rank Salary Within Department:")
window_dept_rank = Window.partitionBy('department').orderBy(col('salary').desc())
result = (df
    .withColumn('dept_salary_rank', rank().over(window_dept_rank))
    .orderBy('department', 'dept_salary_rank')
)
result.select('name', 'department', 'salary', 'dept_salary_rank').show(10)

# ============================================================================
# 5. ROW NUMBER
# ============================================================================

print("\n" + "=" * 80)
print("5. ROW NUMBER")
print("=" * 80)

# Row number overall
print("\n✓ Row Number (sequential 1, 2, 3...):")
window_rownum = Window.orderBy(col('salary').desc())
result = df.withColumn('row_num', row_number().over(window_rownum))
result.select('name', 'salary', 'row_num').show(5)

# Row number within group
print("\n✓ Row Number Within Department:")
window_dept_rownum = Window.partitionBy('department').orderBy(col('salary').desc())
result = (df
    .withColumn('dept_row_num', row_number().over(window_dept_rownum))
    .orderBy('department', 'dept_row_num')
)
result.select('name', 'department', 'dept_row_num').show(10)

# ============================================================================
# 6. LAG & LEAD
# ============================================================================

print("\n" + "=" * 80)
print("6. LAG & LEAD (Offset Functions)")
print("=" * 80)

# LAG - Previous row value
print("\n✓ LAG - Previous Salary:")
window_order = Window.orderBy(col('salary').desc())
result = df.withColumn('prev_salary', lag(col('salary')).over(window_order))
result.select('name', 'salary', 'prev_salary').show(5)

# LEAD - Next row value
print("\n✓ LEAD - Next Salary:")
result = df.withColumn('next_salary', lead(col('salary')).over(window_order))
result.select('name', 'salary', 'next_salary').show(5)

# LAG with default value
print("\n✓ LAG with Default Value:")
result = df.withColumn(
    'prev_salary',
    lag(col('salary'), 1).over(window_order)
)
result.select('name', 'salary', 'prev_salary').show(5)

# LAG within group
print("\n✓ LAG Within Department:")
window_dept_lag = Window.partitionBy('department').orderBy(col('salary').desc())
result = (df
    .withColumn('prev_dept_salary', lag(col('salary')).over(window_dept_lag))
    .orderBy('department', col('salary').desc())
)
result.select('name', 'department', 'salary', 'prev_dept_salary').show(10)

# ============================================================================
# 7. SALARY DIFFERENCE (YoY Style)
# ============================================================================

print("\n" + "=" * 80)
print("7. SALARY DIFFERENCE FROM PREVIOUS")
print("=" * 80)

print("\n✓ Salary Difference:")
window_diff = Window.orderBy(col('salary').desc())
result = (df
    .withColumn('prev_salary', lag(col('salary')).over(window_diff))
    .withColumn('salary_diff', col('salary') - col('prev_salary'))
)
result.select('name', 'salary', 'prev_salary', 'salary_diff').show(5)

# ============================================================================
# 8. RUNNING TOTAL (Cumulative Sum)
# ============================================================================

print("\n" + "=" * 80)
print("8. RUNNING TOTAL (Cumulative Sum)")
print("=" * 80)

# Cumulative sum (from first row to current row)
print("\n✓ Cumulative Salary Total:")
from pyspark.sql.window import Window as W
window_cum = W.orderBy(col('salary').desc()).rangeBetween(W.unboundedPreceding, 0)
result = (df
    .withColumn('cumsum_salary', spark_sum('salary').over(window_cum))
    .orderBy(col('salary').desc())
)
result.select('name', 'salary', 'cumsum_salary').show(10)

# Cumulative sum by department
print("\n✓ Cumulative Salary by Department:")
window_dept_cum = W.partitionBy('department').orderBy(col('salary').desc()).rangeBetween(W.unboundedPreceding, 0)
result = (df
    .withColumn('dept_cumsum', spark_sum('salary').over(window_dept_cum))
    .orderBy('department', col('salary').desc())
)
result.select('name', 'department', 'salary', 'dept_cumsum').show(10)

# ============================================================================
# 9. MOVING AVERAGE
# ============================================================================

print("\n" + "=" * 80)
print("9. MOVING AVERAGE (Rolling Window)")
print("=" * 80)

# 3-row moving average
print("\n✓ 3-Row Moving Average:")
window_moving = W.orderBy(col('salary').desc()).rangeBetween(-2, 0)
result = (df
    .withColumn('salary_ma_3', avg('salary').over(window_moving))
    .orderBy(col('salary').desc())
)
result.select('name', 'salary', 'salary_ma_3').show(10)

# ============================================================================
# 10. PERCENT RANK & NTILE
# ============================================================================

print("\n" + "=" * 80)
print("10. PERCENT RANK & NTILE")
print("=" * 80)

# Percent rank (0 to 1)
print("\n✓ Percent Rank:")
window_pct = Window.orderBy(col('salary'))
result = df.withColumn('salary_pct_rank', percent_rank().over(window_pct))
result.select('name', 'salary', 'salary_pct_rank').show(10)

# NTILE - Divide into N buckets
print("\n✓ Quartiles (divide into 4 buckets):")
window_ntile = Window.orderBy(col('salary'))
result = df.withColumn('salary_quartile', ntile(4).over(window_ntile))
result.select('name', 'salary', 'salary_quartile').show(10)

# ============================================================================
# 11. WINDOW FUNCTIONS WITH CONDITIONS
# ============================================================================

print("\n" + "=" * 80)
print("11. DEPARTMENT SALARY STATISTICS")
print("=" * 80)

# Get department average and compare
print("\n✓ Salary vs Department Average:")
window_dept_avg = W.partitionBy('department')
result = (df
    .withColumn('dept_avg_salary', avg('salary').over(window_dept_avg))
    .withColumn('dept_max_salary', max('salary').over(window_dept_avg))
    .withColumn('dept_min_salary', spark_min('salary').over(window_dept_avg))
    .withColumn('salary_diff_from_avg', col('salary') - col('dept_avg_salary'))
    .orderBy('department', col('salary').desc())
)
result.select('name', 'department', 'salary', 'dept_avg_salary', 'salary_diff_from_avg').show(10)

# ============================================================================
# 12. SQL WINDOW FUNCTIONS
# ============================================================================

print("\n" + "=" * 80)
print("12. SQL WINDOW FUNCTIONS")
print("=" * 80)

df.createOrReplaceTempView("employees")

print("\n✓ SQL Window Function (Rank):")
result = spark.sql("""
    SELECT 
        name,
        salary,
        RANK() OVER (ORDER BY salary DESC) as salary_rank,
        DENSE_RANK() OVER (ORDER BY salary DESC) as dense_rank,
        ROW_NUMBER() OVER (ORDER BY salary DESC) as row_num
    FROM employees
    ORDER BY salary DESC
""")
result.show(10)

print("\n✓ SQL Window with Partition (Department Rank):")
result = spark.sql("""
    SELECT 
        name,
        department,
        salary,
        RANK() OVER (PARTITION BY department ORDER BY salary DESC) as dept_rank
    FROM employees
    ORDER BY department, salary DESC
""")
result.show(10)

# ============================================================================
# 13. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("13. KEY PYSPARK SORTING & WINDOW APIS")
print("=" * 80)

summary = """
SORTING:
  • df.orderBy('col')              - Sort ascending
  • df.orderBy(col('col').desc())  - Sort descending
  • .orderBy('col1', col('col2').desc()) - Multiple columns

WINDOW SPECIFICATION:
  • Window.orderBy(col)            - Order window
  • Window.partitionBy(col)        - Partition window
  • Window.partitionBy().orderBy() - Both

RANKING:
  • rank().over(window)            - Rank with gaps
  • dense_rank().over(window)      - Dense rank no gaps
  • row_number().over(window)      - Sequential numbers

LAG & LEAD:
  • lag(col).over(window)          - Previous value
  • lag(col, n).over(window)       - Previous N rows
  • lead(col).over(window)         - Next value
  • lag(col, 1, default).over()    - With default

AGGREGATES OVER WINDOW:
  • sum(col).over(window)          - Running sum
  • avg(col).over(window)          - Average
  • min(col).over(window)          - Minimum
  • max(col).over(window)          - Maximum
  • count(col).over(window)        - Count

RANGE WINDOW:
  • Window.rangeBetween(start, end) - Specify range
  • Window.unboundedPreceding      - From beginning
  • Window.unboundedFollowing      - To end
  • rangeBetween(-2, 0)            - 3-row window

RANKING ANALYTICS:
  • percent_rank().over(window)    - 0 to 1 percentile
  • ntile(n).over(window)          - Divide into N buckets

SQL:
  • RANK() OVER (ORDER BY ...)     - SQL window syntax
  • PARTITION BY col               - SQL partition
"""
print(summary)

spark.stop()
print("\n✓ All sorting and window operations executed successfully!")
