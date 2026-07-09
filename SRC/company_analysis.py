import pandas as pd
import os

# Read cleaned analyst jobs data
# We expect this file to exist at DATA/CLEANED/cleaned_analyst_jobs.csv
# The script counts jobs by company, returns the top 20 companies,
# saves them to DATA/CLEANED/top_companies.csv and prints the top 20.

df = pd.read_csv('DATA/CLEANED/cleaned_analyst_jobs.csv', low_memory=False)

# Ensure the company column exists; if not, create an empty one to avoid errors
if 'company' not in df.columns:
    df['company'] = ''

# Clean company strings: strip whitespace and fill missing values
df['company'] = df['company'].fillna('').astype(str).str.strip()

# Remove rows with missing or blank company names before counting.
# Define missing/blank values: empty string, NaN, None, and "unknown" (case-insensitive).
# Filter to keep only rows where company is not empty and not "unknown"
df = df[
    (df['company'].notna()) &
    (df['company'] != '') &
    (df['company'].str.lower() != 'unknown')
]

# Count jobs per company
company_counts = df['company'].value_counts()

# Get top 20 companies
top20 = company_counts.head(20).reset_index()
top20.columns = ['company', 'job_count']

# Ensure output directory exists
os.makedirs('DATA/CLEANED', exist_ok=True)

# Save to CSV
top20.to_csv('DATA/CLEANED/top_companies.csv', index=False)

# Print top 20 companies concisely
print('=' * 60)
print('TOP 20 COMPANIES BY JOB COUNT')
print('=' * 60)
for i, row in top20.iterrows():
    print(f"{i+1:>2}. {row['company']:<50} {row['job_count']}")
print('=' * 60)
