"""
PYSPARK: PERFORMANCE TIPS
═════════════════════════

This module demonstrates how to:
1. Caching strategies
2. Repartition vs Coalesce
3. Broadcast joins optimization
4. Adaptive Query Execution (AQE)
5. Query plan analysis
"""

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.functions import col, broadcast, explode
import time

# Initialize Spark Session with AQE enabled
spark = SparkSession.builder \
    .appName("PySpark Performance") \
    .master("local[*]") \
    .config("spark.sql.shuffle.partitions", 4) \
    .config("spark.sql.adaptive.enabled", True) \
    .config("spark.sql.adaptive.coalescePartitions.enabled", True) \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

# Load data
DATA_PATH = '../data/sample_data.csv'
df = spark.read \
    .option("header", True) \
    .option("inferSchema", True) \
    .csv(DATA_PATH)

print("=" * 80)
print("PERFORMANCE TIPS IN PYSPARK")
print("=" * 80)
df.show(3)

# ============================================================================
# 1. UNDERSTANDING QUERY PLANS
# ============================================================================

print("\n" + "=" * 80)
print("1. QUERY PLANS - UNDERSTAND EXECUTION")
print("=" * 80)

print("\n✓ Logical Plan (before optimization):")
filtered = df.filter(col('salary') > 70000)
print("DataFrame query plan (high-level):")
filtered.explain(mode='logical')

print("\n✓ Physical Plan (after optimization):")
print("Optimized execution plan (what Spark actually does):")
filtered.explain(mode='physical')

# ============================================================================
# 2. CACHING STRATEGIES
# ============================================================================

print("\n" + "=" * 80)
print("2. CACHING - REUSE COMPUTED DATA")
print("=" * 80)

# Without cache
print("\n✓ Without caching (recompute each time):")
start = time.time()
for i in range(3):
    result = df.filter(col('salary') > 70000).count()
    print(f"  Run {i+1}: Found {result} employees")
time_without = time.time() - start

# With cache
print("\n✓ With caching (compute once, reuse):")
df_filtered = df.filter(col('salary') > 70000)
df_filtered.cache()  # Store in memory
df_filtered.count()  # Trigger caching
start = time.time()
for i in range(3):
    result = df_filtered.count()
    print(f"  Run {i+1}: Found {result} employees")
time_with = time.time() - start

print(f"\n✓ Cache Performance Benefit: {time_without/max(time_with, 0.001):.1f}x faster")
df_filtered.unpersist()  # Free memory

# ============================================================================
# 3. PERSISTENCE LEVELS
# ============================================================================

print("\n" + "=" * 80)
print("3. PERSISTENCE LEVELS")
print("=" * 80)

from pyspark import StorageLevel

levels = """
✓ PERSISTENCE LEVELS:

MEMORY_ONLY: Fast, uses memory only
  df.persist(StorageLevel.MEMORY_ONLY)

MEMORY_AND_DISK: Fallback to disk if memory full
  df.persist(StorageLevel.MEMORY_AND_DISK)

DISK_ONLY: For very large DataFrames
  df.persist(StorageLevel.DISK_ONLY)

MEMORY_ONLY_2: 2x replication across nodes
  df.persist(StorageLevel.MEMORY_ONLY_2)

OFF_HEAP: Store outside JVM heap (if available)
  df.persist(StorageLevel.OFF_HEAP)

RECOMMENDATION:
  • MEMORY_ONLY if data < available RAM
  • MEMORY_AND_DISK for safeguard
  • Use rarely - only for reused DataFrames
"""
print(levels)

# Example
df_important = df.filter(col('age') > 25)
df_important.persist(StorageLevel.MEMORY_ONLY)
print("\n✓ Cached with MEMORY_ONLY")
print(f"  Partition count: {df_important.rdd.getNumPartitions()}")
df_important.unpersist()

# ============================================================================
# 4. REPARTITION VS COALESCE
# ============================================================================

print("\n" + "=" * 80)
print("4. REPARTITION VS COALESCE")
print("=" * 80)

print(f"\n✓ Original partition count: {df.rdd.getNumPartitions()}")

print("\n✓ Repartition (shuffle, slower but flexible):")
df_repart = df.repartition(8)
print(f"  After repartition(8): {df_repart.rdd.getNumPartitions()} partitions")
print("  → Redistributes data across partitions (network I/O)")

print("\n✓ Coalesce (merge adjacent partitions, faster):")
df_coal = df.repartition(4).coalesce(2)
print(f"  After coalesce(2): {df_coal.rdd.getNumPartitions()} partitions")
print("  → Merges partitions locally (no network I/O)")

print("\n✓ When to use each:")
usage = """
REPARTITION:
  • Increase partitions: df.repartition(more)
  • Change partition column: df.repartition(col('department'))
  • Requires shuffle (slower)
  
COALESCE:
  • Decrease partitions: df.coalesce(fewer)
  • Reduce memory footprint
  • No shuffle (faster)

RULE: Use coalesce when reducing partitions
"""
print(usage)

# ============================================================================
# 5. BROADCAST JOINS
# ============================================================================

print("\n" + "=" * 80)
print("5. BROADCAST JOINS - OPTIMIZE SMALL TABLE JOINS")
print("=" * 80)

# Create small reference table
departments = spark.createDataFrame([
    (1, "Finance"),
    (2, "Engineering"),
    (3, "Sales"),
    (4, "HR")
], ["dept_id", "dept_name"])

print("\n✓ Without broadcast (shuffle join, slower):")
print("Both tables shuffled and joined on all executors")

print("\n✓ With broadcast (optimized, faster):")
print("Small table sent to all executors, no shuffle")

result = df \
    .join(broadcast(departments), on="dept_id", how='left') \
    .select('name', 'salary', 'dept_name')

print("\nJoined result:")
result.show(5)

print("\n✓ When to use broadcast:")
broadcast_tips = """
USE BROADCAST WHEN:
  • Small table (< 100 MB, configurable)
  • Joining large table to small table
  • Want to avoid shuffle operation

DON'T USE WHEN:
  • Both tables are large
  • Small table doesn't fit in executor memory

AUTO BROADCAST THRESHOLD:
  • Default: 100 MB (spark.sql.autoBroadcastJoinThreshold)
  • Spark automatically broadcasts if table < threshold
  • Override: df.join(broadcast(small_df), ...)
"""
print(broadcast_tips)

# ============================================================================
# 6. ADAPTIVE QUERY EXECUTION (AQE)
# ============================================================================

print("\n" + "=" * 80)
print("6. ADAPTIVE QUERY EXECUTION (AQE)")
print("=" * 80)

aquery_info = """
✓ WHAT IS AQE?

Spark SQL optimizes query plan DURING execution based on actual data.

ENABLES:
1. Coalescing Partitions
   → Reduces small partitions automatically
   
2. Dynamic Join Reordering
   → Reorders joins based on actual data size
   
3. Skew Join Optimization
   → Handles skewed partitions (very large vs small)

CONFIGURATION:
  spark.sql.adaptive.enabled = true
  spark.sql.adaptive.coalescePartitions.enabled = true
  spark.sql.adaptive.skewJoin.enabled = true

BENEFITS:
  • Automatically reduces output partitions
  • Detects small final result set
  • Optimizes shuffle operations
  • Great for complex queries
  
EXAMPLE:
  df1.join(df2, ...).join(df3, ...)
  → AQE determines optimal join order based on runtime data
"""
print(aquery_info)

# ============================================================================
# 7. PARTITION BY COLUMN
# ============================================================================

print("\n" + "=" * 80)
print("7. PARTITIONING FOR WRITE PERFORMANCE")
print("=" * 80)

print("\n✓ Write without partitioning:")
print("  df.write.format('parquet').save('output')")
print("  → Slow, no partition structure")

print("\n✓ Write with partitioning:")
print("  df.write.partitionBy('department').format('parquet').save('output')")
print("  → Fast, organized by partition column")

print("\n✓ Benefits of partitioning:")
benefits = """
BENEFITS:
  • Faster reads (prune unnecessary partitions)
  • Parallel write operations
  • Better query performance
  • Data organized logically

EXAMPLE:
  df.write \
    .partitionBy('department', 'year') \
    .format('parquet') \
    .mode('overwrite') \
    .save('employee_data')
  
  → Creates structure:
    employee_data/department=Finance/year=2023/...
    employee_data/department=Engineering/year=2023/...
"""
print(benefits)

# ============================================================================
# 8. AVOID COMMON PITFALLS
# ============================================================================

print("\n" + "=" * 80)
print("8. COMMON PERFORMANCE PITFALLS")
print("=" * 80)

pitfalls = """
✗ SLOW: Too many small partitions
  df.repartition(1000)  # Too many!

✓ FAST: 2-4x number of CPU cores
  df.repartition(num_cores * 2)

✗ SLOW: Collecting large result to driver
  df.collect()  # Brings ALL data to driver memory!

✓ FAST: Aggregate before collect
  df.groupBy('department').agg(count('*')).collect()

✗ SLOW: Repeated filter and cache
  df = df.filter(...)
  df = df.filter(...)
  df.cache()

✓ FAST: Combine filters, then cache
  df = df.filter(cond1 & cond2)
  df.cache()

✗ SLOW: Cartesian joins (cross product)
  df1.join(df2)  # Without join condition!

✓ FAST: Always specify join condition
  df1.join(df2, on='id', how='inner')

✗ SLOW: UDFs instead of built-in functions
  @udf(StringType())
  def upper(s): return s.upper()
  df.withColumn('upper_name', upper(col('name')))

✓ FAST: Use built-in functions
  df.withColumn('upper_name', F.upper(col('name')))

✗ SLOW: No shuffle optimization
  df.join(df2, ...).join(df3, ...).join(df4, ...)

✓ FAST: Broadcast small tables
  df.join(broadcast(df2), ...).join(broadcast(df3), ...)
"""
print(pitfalls)

# ============================================================================
# 9. UNDERSTANDING LAZY EVALUATION
# ============================================================================

print("\n" + "=" * 80)
print("9. LAZY EVALUATION")
print("=" * 80)

lazy_info = """
✓ LAZY EVALUATION CONCEPT:

Operations don't execute immediately:
  df.filter(...)          # Just builds plan
  df.select(...)          # Just builds plan
  df.join(...)            # Just builds plan

Execution happens on ACTIONS:
  df.show()               # Action - executes
  df.count()              # Action - executes
  df.collect()            # Action - executes
  df.write.save()         # Action - executes

BENEFITS:
  • Multiple operations combined into single pass
  • Unnecessary columns dropped automatically
  • Predicates pushed down to source
  • Optimized by Catalyst optimizer

EXAMPLE:
  df = spark.read...
  df = df.filter('salary > 50000')    # No execution yet
  df = df.select('name', 'salary')    # No execution yet
  df.show()                            # NOW it executes!
"""
print(lazy_info)

# ============================================================================
# 10. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("10. KEY PYSPARK PERFORMANCE APIS")
print("=" * 80)

summary = """
CACHING:
  • df.cache()                         - Cache in memory
  • df.persist(StorageLevel.MEMORY)    - Explicit persistence
  • df.unpersist()                     - Free memory

PARTITIONING:
  • df.repartition(num)                - Redistribute (shuffle)
  • df.coalesce(num)                   - Merge partitions (no shuffle)
  • df.repartition(col)                - Repartition by column

JOINS:
  • df.join(other, on, how)            - Regular join
  • df.join(broadcast(small), ...)     - Optimized broadcast join
  • df.join(..., how='left')           - Left outer join

QUERY ANALYSIS:
  • df.explain()                       - Show execution plan
  • df.explain(mode='physical')        - Physical plan
  • df.explain(mode='logical')         - Logical plan

PERSISTENCE:
  • StorageLevel.MEMORY_ONLY           - RAM only (fast)
  • StorageLevel.MEMORY_AND_DISK       - RAM + fallback to disk
  • StorageLevel.DISK_ONLY             - Disk only

WRITE OPTIMIZATION:
  • df.write.partitionBy('col')        - Partition output
  • df.coalesce(1).write.save()        - Single output file

CONFIGURATION:
  • spark.sql.adaptive.enabled         - Enable AQE
  • spark.sql.autoBroadcastJoinThreshold - Broadcast threshold
  • spark.sql.shuffle.partitions       - Default partition count

BEST PRACTICES:
  • Cache only reused DataFrames
  • Use broadcast for small tables
  • Avoid collect on large results
  • Combine filters before cache
  • Use built-in functions over UDFs
  • Partition by query column
  • Use coalesce before write
"""
print(summary)

spark.stop()
print("\n✓ All performance optimization examples executed successfully!")
