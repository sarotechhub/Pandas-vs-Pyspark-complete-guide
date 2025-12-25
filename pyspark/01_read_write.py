"""
PYSPARK: Read/Write & Schema Inspection
════════════════════════════════════════

This module demonstrates how to:
1. Initialize Spark Session (local mode)
2. Read data from different file formats (CSV, JSON, Parquet)
3. Write data to different file formats
4. Inspect schema, data types, and basic statistics
5. Display and preview data efficiently

Key Differences from Pandas:
- PySpark is lazy evaluated (transformations don't execute until action)
- Runs in distributed mode (even in local, it simulates distribution)
- Requires explicit schema definition in some cases
- Uses .show() for preview, not .head()
"""

from pyspark.sql import SparkSession
from pyspark.sql.types import (
    StructType, StructField, IntegerType, StringType, 
    DoubleType, DateType
)
import os

# ============================================================================
# 1. INITIALIZE SPARK SESSION
# ============================================================================

print("=" * 80)
print("1. INITIALIZE SPARK SESSION")
print("=" * 80)

# Create Spark Session (local mode for development)
spark = SparkSession.builder \
    .appName("PySpark DataFrame Examples") \
    .master("local[*]") \
    .config("spark.sql.shuffle.partitions", 4) \
    .getOrCreate()

print("\n✓ Spark Session Created:")
print(f"  App Name: {spark.sparkContext.appName}")
print(f"  Master: {spark.sparkContext.master}")
print(f"  Version: {spark.version}")

# Set log level to reduce verbosity
spark.sparkContext.setLogLevel("WARN")

# ============================================================================
# 2. READING DATA - CSV
# ============================================================================

print("\n" + "=" * 80)
print("2. READING DATA - CSV")
print("=" * 80)

DATA_PATH = '../data/sample_data.csv'

# Basic CSV read with schema inference
df = spark.read \
    .option("header", True) \
    .option("inferSchema", True) \
    .csv(DATA_PATH)

print("\n✓ Basic CSV Read (with schema inference):")
df.show(5)

# CSV read with explicit schema (more efficient in production)
schema = StructType([
    StructField("employee_id", IntegerType(), True),
    StructField("name", StringType(), True),
    StructField("department", StringType(), True),
    StructField("salary", DoubleType(), True),
    StructField("hire_date", StringType(), True),  # Read as string first
    StructField("bonus", DoubleType(), True),
    StructField("age", IntegerType(), True),
    StructField("email", StringType(), True),
    StructField("location", StringType(), True),
])

df_explicit = spark.read \
    .schema(schema) \
    .option("header", True) \
    .csv(DATA_PATH)

print("\n✓ CSV Read with Explicit Schema:")
df_explicit.printSchema()

# CSV with options
df_options = spark.read \
    .option("header", True) \
    .option("inferSchema", True) \
    .option("path", DATA_PATH) \
    .csv()

print("\n✓ CSV Read with Options:")
print(f"  Rows: {df_options.count()}")
print(f"  Columns: {len(df_options.columns)}")

# ============================================================================
# 3. SCHEMA INSPECTION
# ============================================================================

print("\n" + "=" * 80)
print("3. SCHEMA INSPECTION")
print("=" * 80)

# Print schema
print("\n✓ Schema (printSchema):")
df.printSchema()

# Schema as StructType
print("\n✓ Schema Object:")
print(df.schema)

# Column names
print("\n✓ Column Names:")
print(df.columns)

# Column count
print(f"\n✓ Number of Columns: {len(df.columns)}")

# Row count (action - triggers computation)
print(f"✓ Number of Rows: {df.count()}")

# Data types
print("\n✓ Data Types:")
for field in df.schema:
    print(f"  {field.name}: {field.dataType}")

# ============================================================================
# 4. DATA PREVIEW
# ============================================================================

print("\n" + "=" * 80)
print("4. DATA PREVIEW")
print("=" * 80)

# Show first N rows
print("\n✓ Show First 3 Rows:")
df.show(3)

# Show all rows (use carefully - can be expensive!)
print("\n✓ Show All Rows (truncate=False):")
df.show(10, truncate=False)

# Show with custom truncate length
print("\n✓ Show with Custom Truncate:")
df.show(3, truncate=20)

# Convert to Pandas for easier inspection (small data only!)
print("\n✓ Convert to Pandas (for small datasets):")
df_pandas = df.limit(5).toPandas()
print(df_pandas)

# Get first N rows as list of Rows
print("\n✓ First 3 Rows as Python Objects:")
rows = df.take(3)
for row in rows:
    print(f"  {dict(row)}")

# ============================================================================
# 5. STATISTICAL SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("5. STATISTICAL SUMMARY")
print("=" * 80)

# Describe - automatic stats on numeric columns
print("\n✓ Describe (Automatic Statistics):")
df.describe().show()

# Describe specific columns
print("\n✓ Describe Specific Columns:")
df.describe("salary", "age", "bonus").show()

# Manual statistics using SQL
df.createOrReplaceTempView("employees")
spark.sql("""
    SELECT 
        COUNT(*) as count,
        AVG(salary) as avg_salary,
        MIN(salary) as min_salary,
        MAX(salary) as max_salary,
        STDDEV(salary) as stddev_salary
    FROM employees
""").show()

print("\n✓ Percentile Statistics:")
spark.sql("""
    SELECT 
        PERCENTILE_APPROX(salary, 0.25) as percentile_25,
        PERCENTILE_APPROX(salary, 0.50) as percentile_50,
        PERCENTILE_APPROX(salary, 0.75) as percentile_75
    FROM employees
""").show()

# ============================================================================
# 6. WRITING DATA - PARQUET
# ============================================================================

print("\n" + "=" * 80)
print("6. WRITING DATA - PARQUET")
print("=" * 80)

# Create output directory
os.makedirs('../data/output', exist_ok=True)

# Write Parquet (columnar format, compressed)
df.write \
    .mode("overwrite") \
    .parquet('../data/output/employees.parquet')

print("\n✓ Written to Parquet: employees.parquet")

# Read it back
df_parquet = spark.read.parquet('../data/output/employees.parquet')
print("✓ Read from Parquet:")
df_parquet.show(3)

# ============================================================================
# 7. WRITING DATA - CSV
# ============================================================================

print("\n" + "=" * 80)
print("7. WRITING DATA - CSV")
print("=" * 80)

# Write single CSV file (coalesce to 1 partition)
df.coalesce(1) \
    .write \
    .mode("overwrite") \
    .option("header", True) \
    .csv('../data/output/employees_csv')

print("\n✓ Written to CSV: employees_csv/")

# Write multiple partition CSV
df.write \
    .mode("overwrite") \
    .option("header", True) \
    .csv('../data/output/employees_partitioned')

print("✓ Written partitioned CSV: employees_partitioned/")

# ============================================================================
# 8. WRITING DATA - JSON
# ============================================================================

print("\n" + "=" * 80)
print("8. WRITING DATA - JSON")
print("=" * 80)

# Write JSON
df.coalesce(1) \
    .write \
    .mode("overwrite") \
    .json('../data/output/employees.json')

print("\n✓ Written to JSON: employees.json/")

# Read JSON back
df_json = spark.read.json('../data/output/employees.json')
print("✓ Read from JSON:")
df_json.show(3)

# ============================================================================
# 9. PARTITIONED WRITES
# ============================================================================

print("\n" + "=" * 80)
print("9. PARTITIONED WRITES")
print("=" * 80)

# Write with partitioning (by department)
df.write \
    .mode("overwrite") \
    .partitionBy("department") \
    .parquet('../data/output/employees_by_department')

print("\n✓ Written partitioned Parquet: employees_by_department/")
print("  Structure: department=Engineering/, department=HR/, etc.")

# ============================================================================
# 10. CACHING & PERSISTENCE
# ============================================================================

print("\n" + "=" * 80)
print("10. CACHING & PERSISTENCE")
print("=" * 80)

# Cache in memory for repeated operations
df.cache()
print("\n✓ DataFrame cached in memory")

# Check cache status
print(f"✓ Is Cached: {df.is_cached}")

# Trigger evaluation
count = df.count()
print(f"✓ Row count (cached): {count}")

# Remove from cache
df.unpersist()
print("✓ Cache removed")

# ============================================================================
# 11. EXPLAIN QUERY EXECUTION
# ============================================================================

print("\n" + "=" * 80)
print("11. EXPLAIN QUERY EXECUTION")
print("=" * 80)

# Get filtered DataFrame
filtered_df = df.filter(df.salary > 70000)

print("\n✓ Logical Plan:")
filtered_df.explain(mode="simple")

print("\n✓ Extended Plan:")
filtered_df.explain(mode="extended")

# ============================================================================
# 12. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("12. KEY PYSPARK APIS")
print("=" * 80)

summary = """
SPARK SESSION:
  • SparkSession.builder           - Create Spark context
  • .appName()                     - Set application name
  • .master("local[*]")            - Local mode with all cores
  • .config()                      - Set Spark configurations

READ APIs:
  • spark.read.csv()               - CSV files
  • spark.read.parquet()           - Parquet files
  • spark.read.json()              - JSON files
  • .option("header", True)        - CSV has header row
  • .option("inferSchema", True)   - Infer schema automatically
  • .schema(schema)                - Explicit schema

SCHEMA INSPECTION:
  • df.printSchema()               - Display schema tree
  • df.schema                      - Get schema object
  • df.columns                     - Column names list
  • df.count()                     - Row count (action)
  • df.dtypes                      - Column types as list

DATA PREVIEW:
  • df.show(n)                     - Display N rows
  • df.show(truncate=False)        - Don't truncate output
  • df.take(n)                     - Get first N rows
  • df.toPandas()                  - Convert to Pandas (small only!)

STATISTICS:
  • df.describe()                  - Summary statistics
  • df.describe(col1, col2)        - Specific columns
  • Spark SQL PERCENTILE_APPROX()  - Custom percentiles

WRITE APIs:
  • df.write.csv()                 - CSV format
  • df.write.parquet()             - Parquet format
  • df.write.json()                - JSON format
  • .mode("overwrite")             - Overwrite if exists
  • .coalesce(1)                   - Single output file
  • .partitionBy(col)              - Write partitioned

PERFORMANCE:
  • df.cache()                     - Cache in memory
  • df.persist()                   - Persist with strategy
  • df.unpersist()                 - Remove from cache
  • df.explain()                   - Show execution plan
"""
print(summary)

# Stop Spark Session
spark.stop()
print("\n✓ Spark Session stopped!")
