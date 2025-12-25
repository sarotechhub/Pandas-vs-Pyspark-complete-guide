"""
PYSPARK: Joins
════════════════

This module demonstrates how to:
1. Inner, Left, Right, and Outer joins
2. Join on single and multiple columns
3. Handle column name conflicts
4. Broadcast joins for optimization
5. SQL joins

Key Differences from Pandas:
- PySpark uses .join() or SQL merge
- BroadcastHashJoin for small tables
- Multiple join conditions with complex syntax
- Natural joins and cross joins available
"""

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.functions import col, broadcast

# Initialize Spark Session
spark = SparkSession.builder \
    .appName("PySpark Joins") \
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

# Create additional DataFrames for joining
print("\n" + "=" * 80)
print("CREATING ADDITIONAL DATASETS FOR JOINING")
print("=" * 80)

# Department details
departments = spark.createDataFrame([
    ('Engineering', 'Alice Johnson', 500000),
    ('Sales', 'Frank Miller', 300000),
    ('Marketing', 'Carol White', 250000),
    ('HR', 'Grace Lee', 150000)
], ['department', 'dept_manager', 'budget'])

print("\nDepartment Details:")
departments.show()

# Salary grades
salary_grades = spark.createDataFrame([
    (1001, 'A', 3.5),
    (1002, 'B', 4.0),
    (1003, 'A', 3.5),
    (1004, 'C', 5.0),
    (1005, 'B', 4.0),
    (1006, 'A', 3.5),
    (1007, 'C', 5.0),
    (1008, 'C', 5.0),
    (1009, 'B', 4.0),
    (1010, 'A', 3.0)
], ['employee_id', 'grade', 'raise_pct'])

print("\nSalary Grades:")
salary_grades.show()

# Locations
locations = spark.createDataFrame([
    ('New York', 105, 'EST'),
    ('Los Angeles', 110, 'PST'),
    ('Chicago', 100, 'CST'),
    ('Houston', 98, 'CST')
], ['location', 'cost_of_living', 'timezone'])

print("\nLocation Details:")
locations.show()

# ============================================================================
# 1. INNER JOIN (Only matching rows)
# ============================================================================

print("\n" + "=" * 80)
print("1. INNER JOIN")
print("=" * 80)

# Inner join on department
print("\n✓ Inner Join on Department:")
result = df.join(departments, on='department', how='inner')
result.select('name', 'department', 'salary', 'dept_manager', 'budget').show(5)

# Inner join on employee_id
print("\n✓ Inner Join on employee_id:")
result = df.join(salary_grades, on='employee_id', how='inner')
result.select('name', 'salary', 'grade', 'raise_pct').show(5)

# ============================================================================
# 2. LEFT JOIN (All from left, matching from right)
# ============================================================================

print("\n" + "=" * 80)
print("2. LEFT JOIN")
print("=" * 80)

# Left join
print("\n✓ Left Join on Department:")
result = df.join(departments, on='department', how='left')
result.select('name', 'department', 'salary', 'dept_manager').show(5)
print(f"Result rows: {result.count()}")

# Left join with select
print("\n✓ Left Join with Select:")
result = (df
    .join(salary_grades, on='employee_id', how='left')
    .select('name', 'salary', 'grade', 'raise_pct')
)
result.show(5)

# ============================================================================
# 3. RIGHT JOIN (All from right, matching from left)
# ============================================================================

print("\n" + "=" * 80)
print("3. RIGHT JOIN")
print("=" * 80)

# Right join
print("\n✓ Right Join on Department:")
result = df.join(departments, on='department', how='right')
result.select('name', 'department', 'salary', 'dept_manager').show()

# ============================================================================
# 4. OUTER JOIN (Full Outer)
# ============================================================================

print("\n" + "=" * 80)
print("4. OUTER JOIN (FULL OUTER)")
print("=" * 80)

# Outer join
print("\n✓ Outer Join on Department:")
result = df.join(departments, on='department', how='outer')
result.select('name', 'department', 'salary', 'dept_manager').show()
print(f"Result rows: {result.count()}")

# ============================================================================
# 5. JOIN ON MULTIPLE COLUMNS
# ============================================================================

print("\n" + "=" * 80)
print("5. JOIN ON MULTIPLE COLUMNS")
print("=" * 80)

# Create dataset with multiple keys
dept_location = spark.createDataFrame([
    ('Engineering', 'New York', 'NY01'),
    ('Engineering', 'Houston', 'HOU01'),
    ('Sales', 'Los Angeles', 'LA01'),
    ('Sales', 'Chicago', 'CHI01'),
    ('Marketing', 'Chicago', 'CHI02')
], ['department', 'location', 'office_code'])

print("\n✓ Join on Multiple Columns (department + location):")
result = df.join(
    dept_location,
    on=['department', 'location'],
    how='left'
)
result.select('name', 'department', 'location', 'office_code').show(5)

# ============================================================================
# 6. JOIN ON COLUMNS WITH DIFFERENT NAMES
# ============================================================================

print("\n" + "=" * 80)
print("6. JOIN ON COLUMNS WITH DIFFERENT NAMES")
print("=" * 80)

print("\n✓ Join on Different Column Names:")
result = df.join(
    locations,
    df['location'] == locations['location'],
    how='left'
)
result.select('name', 'location', 'cost_of_living', 'timezone').show(5)

# Alternative using col()
print("\n✓ Using col() Expression:")
result = df.join(
    locations,
    col('location') == locations['location'],
    how='left'
)
result.select('name', 'location', 'cost_of_living', 'timezone').show(5)

# ============================================================================
# 7. HANDLING DUPLICATE COLUMN NAMES
# ============================================================================

print("\n" + "=" * 80)
print("7. HANDLING DUPLICATE COLUMN NAMES")
print("=" * 80)

# Create dataset with name conflict
dept_with_name = spark.createDataFrame([
    ('Engineering', 'Tech Dept'),
    ('Sales', 'Sales Dept'),
    ('Marketing', 'Marketing Dept'),
    ('HR', 'HR Dept')
], ['department', 'name'])

print("\n✓ Before Join (name conflict):")
print("Employee table has 'name' column")
print("Department table has 'name' column")

# Join and select specific columns
print("\n✓ After Join (select to avoid conflict):")
result = (df
    .join(dept_with_name, on='department', how='left')
    .select(
        df['name'].alias('emp_name'),
        'department',
        'salary',
        dept_with_name['name'].alias('dept_name')
    )
)
result.show(5)

# ============================================================================
# 8. BROADCAST JOIN (Optimization)
# ============================================================================

print("\n" + "=" * 80)
print("8. BROADCAST JOIN (Small Table Optimization)")
print("=" * 80)

# Broadcast small table for efficient join
print("\n✓ Broadcast Join (departments is small):")
result = df.join(
    broadcast(departments),  # Broadcast small table
    on='department',
    how='left'
)
result.select('name', 'department', 'salary', 'dept_manager').show(5)

# Check execution plan
print("\n✓ Explain Plan (shows broadcast join):")
result.explain(mode='simple')

# ============================================================================
# 9. MULTIPLE JOIN CONDITIONS (Complex)
# ============================================================================

print("\n" + "=" * 80)
print("9. MULTIPLE JOIN CONDITIONS")
print("=" * 80)

# Create dataset for complex join
emp_bonus = spark.createDataFrame([
    ('Engineering', 'New York', 1000),
    ('Engineering', 'Houston', 800),
    ('Sales', 'Los Angeles', 500),
    ('Sales', 'Chicago', 700)
], ['department', 'location', 'bonus_amount'])

print("\n✓ Join on Multiple Conditions (department AND location):")
result = df.join(
    emp_bonus,
    (df['department'] == emp_bonus['department']) & 
    (df['location'] == emp_bonus['location']),
    how='left'
)
result.select('name', 'department', 'location', 'salary', 'bonus_amount').show(5)

# ============================================================================
# 10. CHAINED JOINS
# ============================================================================

print("\n" + "=" * 80)
print("10. CHAINED JOINS")
print("=" * 80)

print("\n✓ Multiple Joins (employees → grades → locations):")
result = (df
    .join(salary_grades, on='employee_id', how='left')
    .join(locations, on='location', how='left')
    .select('name', 'salary', 'grade', 'location', 'cost_of_living')
)
result.show(5)

# ============================================================================
# 11. CROSS JOIN (Cartesian Product)
# ============================================================================

print("\n" + "=" * 80)
print("11. CROSS JOIN (Cartesian Product)")
print("=" * 80)

# Create small datasets for cross join
grades = spark.createDataFrame([('A',), ('B',), ('C',)], ['grade'])
departments_small = spark.createDataFrame([('Engineering',), ('Sales',)], ['dept'])

print("\n✓ Cross Join (all combinations):")
result = departments_small.crossJoin(grades)
print(f"Left rows: {departments_small.count()}, Right rows: {grades.count()}, Result rows: {result.count()}")
result.show()

# ============================================================================
# 12. USING SQL FOR JOINS
# ============================================================================

print("\n" + "=" * 80)
print("12. SQL JOINS")
print("=" * 80)

# Create temp views
df.createOrReplaceTempView("employees")
departments.createOrReplaceTempView("departments")
salary_grades.createOrReplaceTempView("grades")

print("\n✓ SQL Inner Join:")
result = spark.sql("""
    SELECT e.name, e.department, e.salary, d.dept_manager, d.budget
    FROM employees e
    INNER JOIN departments d ON e.department = d.department
""")
result.show(5)

print("\n✓ SQL Left Join with Multiple Tables:")
result = spark.sql("""
    SELECT 
        e.name, 
        e.salary, 
        g.grade, 
        g.raise_pct
    FROM employees e
    LEFT JOIN grades g ON e.employee_id = g.employee_id
""")
result.show(5)

# ============================================================================
# 13. SEMI-JOIN & ANTI-JOIN
# ============================================================================

print("\n" + "=" * 80)
print("13. SEMI-JOIN & ANTI-JOIN")
print("=" * 80)

# Semi-join: Keep rows from left that exist in right
print("\n✓ Semi-Join (employees with grades):")
result = df.join(salary_grades, on='employee_id', how='semi')
print(f"Result rows: {result.count()}")
result.select('name', 'salary').show(5)

# Anti-join: Keep rows from left that don't exist in right
print("\n✓ Anti-Join (employees without grades):")
result = df.join(salary_grades, on='employee_id', how='anti')
print(f"Result rows: {result.count()}")
result.select('name', 'salary').show()

# ============================================================================
# 14. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("14. KEY PYSPARK JOIN APIS")
print("=" * 80)

summary = """
BASIC JOINS:
  • df.join(other)                 - Default inner join
  • df.join(other, on='col')       - Join on column
  • df.join(other, on=['c1', 'c2']) - Multiple columns

JOIN TYPES:
  • how='inner'                    - Only matching rows
  • how='left'                     - All left rows
  • how='right'                    - All right rows
  • how='outer' or 'full'          - All rows from both
  • how='semi'                     - Left rows that exist in right
  • how='anti'                     - Left rows that don't exist in right

DIFFERENT COLUMN NAMES:
  • df.join(other, 
        df['col1'] == other['col2']) - Custom join condition
  • col('col1') == other['col2']   - Using col() function

MULTIPLE CONDITIONS:
  • (cond1) & (cond2)              - AND
  • (cond1) | (cond2)              - OR

OPTIMIZATION:
  • broadcast(small_df)            - Broadcast join for small tables
  • .explain()                     - View execution plan

OTHER JOINS:
  • df.crossJoin(other)            - Cartesian product
  • df.select().distinct().join()  - Natural join effect

SQL JOINS:
  • spark.sql("SELECT ... FROM ... JOIN ...") - SQL syntax

NAMING:
  • df['col'].alias('new_name')    - Rename in select
  • Select specific columns        - Avoid conflicts
"""
print(summary)

spark.stop()
print("\n✓ All join operations executed successfully!")
