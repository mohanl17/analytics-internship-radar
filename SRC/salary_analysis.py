import pandas as pd
import os

# Read cleaned analyst jobs data
df = pd.read_csv('DATA/CLEANED/cleaned_analyst_jobs.csv', low_memory=False)

# Ensure salary_count column exists
if 'salary_count' not in df.columns:
    print("ERROR: salary_count column not found in dataset")
    exit(1)

# Convert salary_count to numeric, coercing errors to NaN
df['salary_count'] = pd.to_numeric(df['salary_count'], errors='coerce')

# Calculate overall salary statistics
# Total rows with valid salary information (non-NaN values)
total_with_salary = df['salary_count'].notna().sum()
total_rows = len(df)

# Calculate summary statistics (NaN values are automatically excluded)
avg_salary_count = df['salary_count'].mean()
median_salary_count = df['salary_count'].median()
min_salary_count = df['salary_count'].min()
max_salary_count = df['salary_count'].max()

# Print overall summary statistics
print('=' * 60)
print('SALARY COUNT ANALYSIS - OVERALL STATISTICS')
print('=' * 60)
print(f"Total jobs in dataset: {total_rows}")
print(f"Jobs with salary information: {total_with_salary}")
print(f"Jobs without salary information: {total_rows - total_with_salary}")
print(f"\nAverage salary count per job: {avg_salary_count:.2f}")
print(f"Median salary count per job: {median_salary_count:.2f}")
print(f"Min salary count: {min_salary_count:.0f}")
print(f"Max salary count: {max_salary_count:.0f}")

# GROUP BY COMPANY: Calculate average salary count for top 20 companies
# Filter to jobs with valid company names (same logic as company_analysis.py)
df_company = df[
    (df['company'].notna()) &
    (df['company'] != '') &
    (df['company'].str.lower() != 'unknown')
].copy()

company_salary_summary = df_company.groupby('company').agg({
    'salary_count': ['count', 'mean', 'median', 'min', 'max']
}).reset_index()

# Flatten multi-level column names
company_salary_summary.columns = ['company', 'job_count', 'avg_salary_count', 'median_salary_count', 'min_salary_count', 'max_salary_count']

# Sort by job count descending and get top 20
company_salary_summary = company_salary_summary.sort_values('job_count', ascending=False).head(20)

# Round numeric columns for readability
for col in ['avg_salary_count', 'median_salary_count', 'min_salary_count', 'max_salary_count']:
    company_salary_summary[col] = company_salary_summary[col].round(2)

# GROUP BY LOCATION: Calculate average salary count for top 20 locations
# Filter to jobs with valid locations (same logic as location_analysis.py)
df_location = df[
    (df['location'].notna()) &
    (df['location'] != '') &
    (df['location'].str.lower() != 'unknown')
].copy()

location_salary_summary = df_location.groupby('location').agg({
    'salary_count': ['count', 'mean', 'median', 'min', 'max']
}).reset_index()

# Flatten multi-level column names
location_salary_summary.columns = ['location', 'job_count', 'avg_salary_count', 'median_salary_count', 'min_salary_count', 'max_salary_count']

# Sort by job count descending and get top 20
location_salary_summary = location_salary_summary.sort_values('job_count', ascending=False).head(20)

# Round numeric columns for readability
for col in ['avg_salary_count', 'median_salary_count', 'min_salary_count', 'max_salary_count']:
    location_salary_summary[col] = location_salary_summary[col].round(2)

# Ensure output directory exists
os.makedirs('DATA/CLEANED', exist_ok=True)

# Save results to CSV files
company_salary_summary.to_csv('DATA/CLEANED/company_salary_summary.csv', index=False)
location_salary_summary.to_csv('DATA/CLEANED/location_salary_summary.csv', index=False)

# Print top 20 companies by salary count
print('\n' + '=' * 60)
print('TOP 20 COMPANIES BY JOB COUNT (WITH SALARY STATS)')
print('=' * 60)
print(f"{'Rank':<5} {'Company':<35} {'Jobs':<6} {'Avg Salary':<12} {'Median':<10}")
print('-' * 60)
for i, row in company_salary_summary.iterrows():
    print(f"{i+1:<5} {row['company']:<35} {row['job_count']:<6.0f} {row['avg_salary_count']:<12.2f} {row['median_salary_count']:<10.2f}")

# Print top 20 locations by salary count
print('\n' + '=' * 60)
print('TOP 20 LOCATIONS BY JOB COUNT (WITH SALARY STATS)')
print('=' * 60)
print(f"{'Rank':<5} {'Location':<35} {'Jobs':<6} {'Avg Salary':<12} {'Median':<10}")
print('-' * 60)
for i, row in location_salary_summary.iterrows():
    print(f"{i+1:<5} {row['location']:<35} {row['job_count']:<6.0f} {row['avg_salary_count']:<12.2f} {row['median_salary_count']:<10.2f}")

print('\n' + '=' * 60)
print('Results saved to:')
print('  - DATA/CLEANED/company_salary_summary.csv')
print('  - DATA/CLEANED/location_salary_summary.csv')
print('=' * 60)
