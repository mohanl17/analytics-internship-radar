import pandas as pd
import os

# Read cleaned analyst jobs data
# We expect this file to exist at DATA/CLEANED/cleaned_analyst_jobs.csv
# The script counts jobs by location, returns the top 20 locations,
# saves them to DATA/CLEANED/top_locations.csv and prints the top 20.

df = pd.read_csv('DATA/CLEANED/cleaned_analyst_jobs.csv', low_memory=False)

# Ensure the location column exists; if not, create an empty one to avoid errors
if 'location' not in df.columns:
    df['location'] = ''

# Clean location strings: strip whitespace and fill missing values
df['location'] = df['location'].fillna('').astype(str).str.strip()

# Remove rows with missing or blank locations before counting.
# Define missing/blank values: empty string, NaN, None, and "unknown" (case-insensitive).
# Filter to keep only rows where location is not empty and not "unknown"
df = df[
    (df['location'].notna()) &
    (df['location'] != '') &
    (df['location'].str.lower() != 'unknown')
]

# Count jobs per location
location_counts = df['location'].value_counts()

# Get top 20 locations
top20 = location_counts.head(20).reset_index()
top20.columns = ['location', 'job_count']

# Ensure output directory exists
os.makedirs('DATA/CLEANED', exist_ok=True)

# Save to CSV
top20.to_csv('DATA/CLEANED/top_locations.csv', index=False)

# Print top 20 locations concisely
print('=' * 60)
print('TOP 20 LOCATIONS BY JOB COUNT')
print('=' * 60)
for i, row in top20.iterrows():
    print(f"{i+1:>2}. {row['location']:<50} {row['job_count']}")
print('=' * 60)
