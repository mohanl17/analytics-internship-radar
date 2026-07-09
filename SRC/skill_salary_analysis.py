import pandas as pd
import re
import os

# Read cleaned analyst jobs data
df = pd.read_csv('DATA/CLEANED/cleaned_analyst_jobs.csv', low_memory=False)

# Ensure salary_count column exists and is numeric
if 'salary_count' not in df.columns:
    print("ERROR: salary_count column not found in dataset")
    exit(1)

df['salary_count'] = pd.to_numeric(df['salary_count'], errors='coerce')

# Define the skills we want to analyze
skills_to_analyze = [
    'Python',
    'SQL',
    'Tableau',
    'Power BI',
    'Excel',
    'AWS',
    'Azure',
    'Snowflake',
    'Spark'
]

# List to store results for each skill
skill_salary_results = []

# For each skill, calculate salary statistics for jobs that mention the skill
for skill in skills_to_analyze:
    # Create regex pattern for the skill (using same logic as skill_demand_analysis.py)
    if skill.lower() == 'r':
        # Special handling for single letter 'R'
        pattern = r'(?<![A-Za-z0-9_])r(?![A-Za-z0-9_])'
    elif skill.lower() == 'power bi':
        # Allow flexible whitespace between Power and BI
        pattern = r'\bpower\s+bi\b'
    else:
        # Default: whole-word matching
        pattern = r'\b' + re.escape(skill) + r'\b'
    
    # Create a boolean mask for rows that mention this skill
    # Search in both description and job_title columns
    skill_mask = df.apply(
        lambda row: (
            bool(re.search(pattern, str(row.get('description', '')), re.IGNORECASE)) or
            bool(re.search(pattern, str(row.get('job_title', '')), re.IGNORECASE))
        ),
        axis=1
    )
    
    # Split into jobs with and without the skill
    jobs_with_skill = df[skill_mask]
    
    # Calculate statistics for jobs mentioning the skill
    job_count_with = len(jobs_with_skill)
    avg_salary_with = jobs_with_skill['salary_count'].mean()
    median_salary_with = jobs_with_skill['salary_count'].median()
    
    # Store results
    skill_salary_results.append({
        'skill': skill,
        'job_count': job_count_with,
        'avg_salary': round(avg_salary_with, 2) if pd.notna(avg_salary_with) else None,
        'median_salary': round(median_salary_with, 2) if pd.notna(median_salary_with) else None
    })

# Convert results to DataFrame
results_df = pd.DataFrame(skill_salary_results)

# Sort by average salary in descending order
results_df = results_df.sort_values('avg_salary', ascending=False, na_position='last').reset_index(drop=True)

# Ensure output directory exists
os.makedirs('DATA/CLEANED', exist_ok=True)

# Save to CSV
results_df.to_csv('DATA/CLEANED/skill_salary_premium.csv', index=False)

# Print results
print('=' * 70)
print('SKILL-BASED SALARY ANALYSIS')
print('=' * 70)
print(f"\n{'Skill':<20} {'Job Count':<12} {'Avg Salary':<15} {'Median Salary':<15}")
print('-' * 70)

for i, row in results_df.iterrows():
    salary_str = f"{row['avg_salary']:,.2f}" if pd.notna(row['avg_salary']) else "N/A"
    median_str = f"{row['median_salary']:,.2f}" if pd.notna(row['median_salary']) else "N/A"
    print(f"{row['skill']:<20} {row['job_count']:<12} {salary_str:<15} {median_str:<15}")

print('\n' + '=' * 70)
print('Results saved to: DATA/CLEANED/skill_salary_premium.csv')
print('=' * 70)
