"""
PYSPARK: DateTime & String Operations
═════════════════════════════════════

This module demonstrates how to:
1. Convert and parse datetime columns
2. Extract date components
3. Calculate date differences
4. String operations (split, replace, substring)
5. Date formatting and arithmetic
"""

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.functions import (
    col, to_timestamp, year, month, dayofmonth, quarter,
    dayofweek, datediff, to_date, date_format,
    concat, substring, split, upper, lower, length,
    regexp_replace, regexp_extract, trim
)

# Initialize Spark Session
spark = SparkSession.builder \
    .appName("PySpark DateTime & String Operations") \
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
# 1. DATETIME OPERATIONS
# ============================================================================

print("\n" + "=" * 80)
print("1. DATETIME OPERATIONS")
print("=" * 80)

print("\n✓ hire_date type:")
df.printSchema()

# Extract year, month, day
print("\n✓ Extract Date Components:")
result = df.select(
    'hire_date',
    year(col('hire_date')).alias('hire_year'),
    month(col('hire_date')).alias('hire_month'),
    dayofmonth(col('hire_date')).alias('hire_day'),
    quarter(col('hire_date')).alias('hire_quarter'),
    dayofweek(col('hire_date')).alias('dayofweek')
)
result.show(5)

# ============================================================================
# 2. DATE DIFFERENCES
# ============================================================================

print("\n" + "=" * 80)
print("2. DATE DIFFERENCES")
print("=" * 80)

# Days employed
print("\n✓ Days Since Hire:")
from pyspark.sql.functions import current_date
result = df.select(
    'name',
    'hire_date',
    datediff(current_date(), col('hire_date')).alias('days_employed')
)
result.show(5)

# Years employed
print("\n✓ Years Employed (approximate):")
result = df.select(
    'name',
    'hire_date',
    (datediff(current_date(), col('hire_date')) / 365.25).alias('years_employed')
)
result.show(5)

# ============================================================================
# 3. DATE ARITHMETIC
# ============================================================================

print("\n" + "=" * 80)
print("3. DATE ARITHMETIC")
print("=" * 80)

from pyspark.sql.functions import date_add, date_sub, add_months

# Add days
print("\n✓ Add 30 Days to Hire Date:")
result = df.select(
    'hire_date',
    date_add(col('hire_date'), 30).alias('future_date')
)
result.show(5)

# Add months
print("\n✓ Add 6 Months:")
result = df.select(
    'hire_date',
    add_months(col('hire_date'), 6).alias('future_6m')
)
result.show(5)

# Subtract days
print("\n✓ Subtract 10 Days:")
result = df.select(
    'hire_date',
    date_sub(col('hire_date'), 10).alias('past_date')
)
result.show(5)

# ============================================================================
# 4. DATE FORMATTING
# ============================================================================

print("\n" + "=" * 80)
print("4. DATE FORMATTING")
print("=" * 80)

# Format date
print("\n✓ Format Date as String:")
result = df.select(
    'hire_date',
    date_format(col('hire_date'), 'yyyy-MM-dd').alias('date_str'),
    date_format(col('hire_date'), 'MM/dd/yyyy').alias('date_custom')
)
result.show(5)

# ============================================================================
# 5. STRING OPERATIONS
# ============================================================================

print("\n" + "=" * 80)
print("5. STRING OPERATIONS")
print("=" * 80)

# Upper/lowercase
print("\n✓ Uppercase:")
result = df.select(
    'name',
    upper(col('name')).alias('name_upper')
)
result.show(3)

# Length
print("\n✓ String Length:")
result = df.select(
    'name',
    length(col('name')).alias('name_len')
)
result.show(5)

# ============================================================================
# 6. STRING SPLIT & EXTRACT
# ============================================================================

print("\n" + "=" * 80)
print("6. STRING SPLIT & EXTRACT")
print("=" * 80)

# Split email
print("\n✓ Extract Domain from Email:")
result = df.select(
    'email',
    split(col('email'), '@')[1].alias('email_domain')
)
result.show(5)

# Extract first name from email
print("\n✓ Extract Email Username (before @):")
result = df.select(
    'email',
    split(col('email'), '@')[0].alias('email_user')
)
result.show(5)

# ============================================================================
# 7. STRING SUBSTRING
# ============================================================================

print("\n" + "=" * 80)
print("7. STRING SUBSTRING")
print("=" * 80)

# First N characters
print("\n✓ First 4 Characters of Name:")
result = df.select(
    'name',
    substring(col('name'), 1, 4).alias('name_short')
)
result.show(5)

# Extract from position
print("\n✓ Extract from Position 2, Length 3:")
result = df.select(
    'name',
    substring(col('name'), 2, 3).alias('name_substr')
)
result.show(5)

# ============================================================================
# 8. STRING REPLACE & REGEX
# ============================================================================

print("\n" + "=" * 80)
print("8. STRING REPLACE & REGEX")
print("=" * 80)

# Replace
print("\n✓ Replace Text:")
result = df.select(
    'department',
    regexp_replace(col('department'), 'Engineering', 'ENG').alias('dept_code')
)
result.show(5)

# Regex extract (extract numbers)
print("\n✓ Regex Extract (first digit of salary):")
result = df.select(
    'salary',
    regexp_extract(col('salary').cast('string'), r'(\d)', 0).alias('first_digit')
)
result.show(5)

# ============================================================================
# 9. STRING CONTAINS & PATTERN MATCHING
# ============================================================================

print("\n" + "=" * 80)
print("9. STRING CONTAINS & PATTERN MATCHING")
print("=" * 80)

# Check if contains
print("\n✓ Filter: Email Contains 'alice':")
result = df.filter(col('email').like('%alice%'))
result.select('name', 'email').show(5)

# Regex like
print("\n✓ Filter: Department Matches Pattern:")
result = df.filter(col('department').like('%ing%'))
result.select('name', 'department').show(5)

# ============================================================================
# 10. CONCAT STRINGS
# ============================================================================

print("\n" + "=" * 80)
print("10. CONCATENATE STRINGS")
print("=" * 80)

from pyspark.sql.functions import concat_ws

# Concat with separator
print("\n✓ Concatenate with Separator:")
result = df.select(
    'name',
    'department',
    'location',
    concat_ws(' - ', col('name'), col('department'), col('location')).alias('full_info')
)
result.show(5)

# ============================================================================
# 11. TRIM FUNCTIONS
# ============================================================================

print("\n" + "=" * 80)
print("11. TRIM WHITESPACE")
print("=" * 80)

# Create test data with spaces
test_df = spark.createDataFrame([
    ('  hello  ',),
    ('world  ',),
    ('  pandas  ',)
], ['text'])

print("\n✓ Trim Spaces:")
result = test_df.select(
    'text',
    trim(col('text')).alias('trimmed')
)
result.show()

# ============================================================================
# 12. PARSE DATES
# ============================================================================

print("\n" + "=" * 80)
print("12. PARSE & CONVERT DATES")
print("=" * 80)

# Create string dates
string_date_df = spark.createDataFrame([
    ('2020-01-15',),
    ('2021-06-20',),
    ('2019-03-10',)
], ['date_str'])

print("\n✓ Parse String to Date:")
result = string_date_df.select(
    'date_str',
    to_date(col('date_str')).alias('date_parsed')
)
result.show()

# Parse with format
print("\n✓ Parse with Custom Format (MM/dd/yyyy):")
string_date_df2 = spark.createDataFrame([
    ('01/15/2020',),
    ('06/20/2021',),
    ('03/10/2019',)
], ['date_str'])

result = string_date_df2.select(
    'date_str',
    to_date(col('date_str'), 'MM/dd/yyyy').alias('date_parsed')
)
result.show()

# ============================================================================
# 13. SQL DATETIME & STRING OPERATIONS
# ============================================================================

print("\n" + "=" * 80)
print("13. SQL DATETIME & STRING OPERATIONS")
print("=" * 80)

df.createOrReplaceTempView("employees")

print("\n✓ SQL Date Operations:")
result = spark.sql("""
    SELECT 
        name,
        hire_date,
        YEAR(hire_date) as hire_year,
        MONTH(hire_date) as hire_month,
        DATEDIFF(CURDATE(), hire_date) as days_employed
    FROM employees
    LIMIT 5
""")
result.show()

print("\n✓ SQL String Operations:")
result = spark.sql("""
    SELECT 
        name,
        email,
        UPPER(name) as name_upper,
        SUBSTRING(name, 1, 4) as name_short,
        LENGTH(name) as name_length
    FROM employees
    LIMIT 5
""")
result.show()

# ============================================================================
# 14. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("14. KEY PYSPARK DATETIME & STRING APIS")
print("=" * 80)

summary = """
DATETIME CONVERSION:
  • to_date(col)                  - String to date
  • to_date(col, 'format')        - Custom format
  • to_timestamp(col)             - String to timestamp

EXTRACT DATE PARTS:
  • year(col)                     - Extract year
  • month(col)                    - Extract month
  • dayofmonth(col)               - Extract day
  • quarter(col)                  - Quarter (1-4)
  • dayofweek(col)                - Day of week (1-7)
  • dayofyear(col)                - Day of year

DATE ARITHMETIC:
  • date_add(col, days)           - Add days
  • date_sub(col, days)           - Subtract days
  • add_months(col, months)       - Add months
  • datediff(col1, col2)          - Days between
  • current_date()                - Today's date
  • current_timestamp()           - Current timestamp

FORMATTING:
  • date_format(col, format)      - Format as string
  • 'yyyy-MM-dd'                  - Date format

STRING FUNCTIONS:
  • upper(col)                    - Uppercase
  • lower(col)                    - Lowercase
  • length(col)                   - String length
  • substring(col, start, length) - Extract substring
  • trim(col)                     - Remove spaces
  • ltrim(col)                    - Left trim
  • rtrim(col)                    - Right trim

STRING SPLIT & EXTRACT:
  • split(col, delim)[index]      - Split string
  • regexp_extract(col, pattern, group) - Extract pattern
  • substring(col, start, len)    - Extract substring

STRING SEARCH & REPLACE:
  • col.like('%pattern%')         - Pattern match
  • regexp_replace(col, old, new) - Regex replace
  • concat_ws(sep, col1, col2)    - Concatenate

OTHER:
  • col.alias('name')             - Rename column
"""
print(summary)

spark.stop()
print("\n✓ All datetime and string operations executed successfully!")
