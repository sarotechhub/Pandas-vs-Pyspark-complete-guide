"""
PANDAS: DateTime & String Operations
════════════════════════════════════

This module demonstrates how to:
1. Parse and convert to datetime
2. Extract year, month, day
3. Calculate date differences
4. String operations (split, replace, regex)
5. Date arithmetic and formatting
"""

import pandas as pd
import numpy as np
import re

# Load data
DATA_PATH = '../data/sample_data.csv'
df = pd.read_csv(DATA_PATH, parse_dates=['hire_date'])

print("=" * 80)
print("ORIGINAL DATA")
print("=" * 80)
print(df.head())

# ============================================================================
# 1. DATETIME OPERATIONS
# ============================================================================

print("\n" + "=" * 80)
print("1. DATETIME OPERATIONS")
print("=" * 80)

# Check dtype
print(f"\n✓ hire_date dtype: {df['hire_date'].dtype}")

# Extract year, month, day
print("\n✓ Extract Date Components:")
df['hire_year'] = df['hire_date'].dt.year
df['hire_month'] = df['hire_date'].dt.month
df['hire_day'] = df['hire_date'].dt.day
df['hire_quarter'] = df['hire_date'].dt.quarter
df['hire_dayofweek'] = df['hire_date'].dt.dayofweek
print(df[['hire_date', 'hire_year', 'hire_month', 'hire_day', 'hire_quarter']].head())

# ============================================================================
# 2. DATE DIFFERENCES
# ============================================================================

print("\n" + "=" * 80)
print("2. DATE DIFFERENCES")
print("=" * 80)

# Days since hire
print("\n✓ Days Since Hire:")
df['days_employed'] = (pd.Timestamp.now() - df['hire_date']).dt.days
print(df[['name', 'hire_date', 'days_employed']].head())

# Years employed
print("\n✓ Years Employed (approximate):")
df['years_employed'] = (pd.Timestamp.now() - df['hire_date']).dt.days / 365.25
df['years_employed'] = df['years_employed'].round(2)
print(df[['name', 'hire_date', 'years_employed']].head())

# ============================================================================
# 3. DATE ARITHMETIC
# ============================================================================

print("\n" + "=" * 80)
print("3. DATE ARITHMETIC")
print("=" * 80)

# Add days
print("\n✓ Add 30 Days to Hire Date:")
df['future_date'] = df['hire_date'] + pd.Timedelta(days=30)
print(df[['hire_date', 'future_date']].head())

# Add months (approximation)
print("\n✓ Add 6 Months:")
df['future_6m'] = df['hire_date'] + pd.DateOffset(months=6)
print(df[['hire_date', 'future_6m']].head())

# ============================================================================
# 4. DATE FORMATTING
# ============================================================================

print("\n" + "=" * 80)
print("4. DATE FORMATTING")
print("=" * 80)

# Format date as string
print("\n✓ Format Date as String:")
df['date_str'] = df['hire_date'].dt.strftime('%Y-%m-%d')
print(df[['hire_date', 'date_str']].head())

# Custom format
print("\n✓ Custom Format (MM/DD/YYYY):")
df['date_custom'] = df['hire_date'].dt.strftime('%m/%d/%Y')
print(df[['hire_date', 'date_custom']].head())

# ============================================================================
# 5. STRING OPERATIONS
# ============================================================================

print("\n" + "=" * 80)
print("5. STRING OPERATIONS")
print("=" * 80)

# Upper/lowercase
print("\n✓ Uppercase:")
df['name_upper'] = df['name'].str.upper()
print(df[['name', 'name_upper']].head())

# Length
print("\n✓ String Length:")
df['name_len'] = df['name'].str.len()
print(df[['name', 'name_len']].head())

# Contains
print("\n✓ Contains 'a' (case-insensitive):")
df['has_a'] = df['name'].str.contains('a', case=False)
print(df[['name', 'has_a']].head())

# ============================================================================
# 6. STRING SPLIT & EXTRACT
# ============================================================================

print("\n" + "=" * 80)
print("6. STRING SPLIT & EXTRACT")
print("=" * 80)

# Split email
print("\n✓ Extract Domain from Email:")
df['email_domain'] = df['email'].str.split('@').str[1]
print(df[['email', 'email_domain']].head())

# Extract first name
print("\n✓ Extract First Name (before @):")
df['email_user'] = df['email'].str.split('.').str[0]
print(df[['email', 'email_user']].head())

# ============================================================================
# 7. STRING REPLACE & REGEX
# ============================================================================

print("\n" + "=" * 80)
print("7. STRING REPLACE & REGEX")
print("=" * 80)

# Replace
print("\n✓ Replace Text:")
df['dept_code'] = df['department'].str.replace('Engineering', 'ENG')
print(df[['department', 'dept_code']].head())

# Regex extraction
print("\n✓ Regex Extract (extract numbers):")
df['salary_str'] = df['salary'].astype(str)
df['salary_first_digit'] = df['salary_str'].str.extract(r'(\d)')[0]
print(df[['salary', 'salary_first_digit']].head())

# ============================================================================
# 8. STRING SLICING
# ============================================================================

print("\n" + "=" * 80)
print("8. STRING SLICING")
print("=" * 80)

# First N characters
print("\n✓ First 4 Characters of Name:")
df['name_short'] = df['name'].str[:4]
print(df[['name', 'name_short']].head())

# Last N characters
print("\n✓ Last 4 Characters of Email:")
df['email_suffix'] = df['email'].str[-4:]
print(df[['email', 'email_suffix']].head())

# ============================================================================
# 9. STRIP & LSTRIP & RSTRIP
# ============================================================================

print("\n" + "=" * 80)
print("9. STRIP WHITESPACE")
print("=" * 80)

# Create test data with spaces
test_df = pd.DataFrame({
    'text': ['  hello  ', 'world  ', '  pandas  ']
})

print("\n✓ Strip Leading & Trailing Spaces:")
test_df['stripped'] = test_df['text'].str.strip()
print(test_df)

# ============================================================================
# 10. DATETIME PARSING
# ============================================================================

print("\n" + "=" * 80)
print("10. PARSE STRING TO DATETIME")
print("=" * 80)

# Create string dates
string_dates = pd.DataFrame({
    'date_str': ['2020-01-15', '2021-06-20', '2019-03-10']
})

# Parse to datetime
print("\n✓ Parse String to DateTime:")
string_dates['date_parsed'] = pd.to_datetime(string_dates['date_str'])
print(string_dates)

# Parse with format
print("\n✓ Parse with Custom Format:")
string_dates2 = pd.DataFrame({
    'date_str': ['01/15/2020', '06/20/2021', '03/10/2019']
})
string_dates2['date_parsed'] = pd.to_datetime(string_dates2['date_str'], format='%m/%d/%Y')
print(string_dates2)

# ============================================================================
# 11. DATETIME PERIODS & RANGES
# ============================================================================

print("\n" + "=" * 80)
print("11. DATETIME PERIODS & RANGES")
print("=" * 80)

# Date range
print("\n✓ Create Date Range (10 days):")
date_range = pd.date_range('2023-01-01', periods=10, freq='D')
print(date_range)

# Business days
print("\n✓ Business Days (excluding weekends):")
bday_range = pd.bdate_range('2023-01-01', periods=5)
print(bday_range)

# ============================================================================
# 12. DATETIME TIMEZONE
# ============================================================================

print("\n" + "=" * 80)
print("12. TIMEZONE OPERATIONS")
print("=" * 80)

# Localize to timezone
print("\n✓ Add Timezone (UTC):")
df['hire_date_utc'] = df['hire_date'].dt.tz_localize('UTC')
print(df[['hire_date', 'hire_date_utc']].head())

# Convert timezone
print("\n✓ Convert to EST:")
df['hire_date_est'] = df['hire_date_utc'].dt.tz_convert('US/Eastern')
print(df[['hire_date_est']].head())

# ============================================================================
# 13. SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("13. KEY PANDAS DATETIME & STRING APIS")
print("=" * 80)

summary = """
DATETIME PARSING:
  • pd.to_datetime('str')          - Parse string to datetime
  • pd.to_datetime(series)         - Parse Series
  • format='%Y-%m-%d'              - Specify format

EXTRACT DATE PARTS:
  • df['date'].dt.year             - Extract year
  • .dt.month, .dt.day             - Extract month, day
  • .dt.quarter                    - Quarter (1-4)
  • .dt.dayofweek                  - Day of week (0-6)
  • .dt.dayofyear                  - Day of year

DATE ARITHMETIC:
  • df['date'] + pd.Timedelta(days=1) - Add days
  • pd.Timedelta(weeks=1)          - Add weeks
  • pd.DateOffset(months=1)        - Add months
  • (date1 - date2).dt.days        - Days between

FORMATTING:
  • df['date'].dt.strftime(fmt)    - Format as string
  • '%Y-%m-%d'                     - Year-Month-Day
  • '%m/%d/%Y'                     - MM/DD/YYYY

STRING METHODS (.str):
  • df['col'].str.upper()          - Uppercase
  • df['col'].str.lower()          - Lowercase
  • df['col'].str.len()            - Length
  • df['col'].str.strip()          - Remove spaces
  • df['col'].str.lstrip()         - Left strip
  • df['col'].str.rstrip()         - Right strip

STRING SEARCH & REPLACE:
  • df['col'].str.contains(text)   - Check if contains
  • df['col'].str.startswith(text) - Starts with
  • df['col'].str.endswith(text)   - Ends with
  • df['col'].str.replace(old, new)- Replace text
  • df['col'].str.find(text)       - Find position

STRING SPLIT & SLICE:
  • df['col'].str.split(sep)       - Split string
  • df['col'].str[start:end]       - Slice string
  • df['col'].str[:n]              - First N chars
  • df['col'].str[-n:]             - Last N chars

REGEX:
  • df['col'].str.contains(pattern) - Regex match
  • df['col'].str.extract(pattern) - Extract pattern
  • df['col'].str.replace(pattern, repl) - Regex replace

DATETIME RANGES:
  • pd.date_range(start, periods)  - Date range
  • pd.bdate_range(start, periods) - Business days
  • freq='D'/'H'/'M'/'Y'           - Frequency
"""
print(summary)

print("\n✓ All datetime and string operations executed successfully!")
