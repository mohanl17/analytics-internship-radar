import pandas as pd
import re

# Read the Glassdoor CSV file from project root
df = pd.read_csv('DATA/archive/glassdoor.csv', low_memory=False)

# Store original row count before any filtering
original_count = len(df)

# Select only the columns we need
columns_to_keep = [
    'gaTrackerData.jobTitle',
    'gaTrackerData.empName',
    'gaTrackerData.location',
    'gaTrackerData.industry',
    'job.description',
    'salary.salaries',
    'rating.starRating'
]

# Filter to keep only columns that exist in the dataframe
available_columns = [col for col in columns_to_keep if col in df.columns]
df = df[available_columns]

# Rename columns to simpler names for clarity
rename_map = {
    'gaTrackerData.jobTitle': 'job_title',
    'gaTrackerData.empName': 'company',
    'gaTrackerData.location': 'location',
    'gaTrackerData.industry': 'industry',
    'job.description': 'description',
    'salary.salaries': 'salary_count',
    'rating.starRating': 'rating'
}
df = df.rename(columns=rename_map)

# Define analyst-related job titles to filter on
analyst_keywords = [
    'data analyst',
    'business analyst',
    'product analyst',
    'business intelligence',
    'bi analyst',
    'analytics',
    'data scientist'
]

# Filter rows where job_title contains any of the analyst keywords (case-insensitive)
mask = df['job_title'].fillna('').str.lower().str.contains('|'.join(analyst_keywords), na=False)
df = df[mask]

# Remove HTML tags from description column
def remove_html_tags(text):
    """Remove HTML tags from text while preserving plain text content."""
    if pd.isna(text):
        return text
    return re.sub(r'<[^>]+>', '', str(text))

df['description'] = df['description'].apply(remove_html_tags)

# Create the CLEANED directory if it doesn't exist
import os
os.makedirs('DATA/CLEANED', exist_ok=True)

# Save cleaned data to CSV
df.to_csv('DATA/CLEANED/cleaned_analyst_jobs.csv', index=False)

# Print summary statistics
print("=" * 60)
print("GLASSDOOR JOBS CLEANING COMPLETE")
print("=" * 60)
print(f"Original row count: {original_count}")
print(f"Cleaned row count (analyst jobs only): {len(df)}")
print(f"Rows removed: {original_count - len(df)}")
print(f"\nSaved to: DATA/CLEANED/cleaned_analyst_jobs.csv")
print("=" * 60)
