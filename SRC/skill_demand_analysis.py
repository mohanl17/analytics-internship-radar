import pandas as pd
import re

# Read the cleaned analyst jobs data
df = pd.read_csv('DATA/CLEANED/cleaned_analyst_jobs.csv')

# Define the skills we want to search for in job descriptions.
# We'll use a case-insensitive search pattern.
skills_to_find = [
    'Python',
    'SQL',
    'Tableau',
    'Power BI',
    'Excel',
    'AWS',
    'Azure',
    'Snowflake',
    'Spark',
    'Machine Learning',
    'Statistics',
    'R',
    'Pandas'
]

# Initialize a dictionary to store skill counts
skill_counts = {skill: 0 for skill in skills_to_find}

# Total number of jobs in the dataset
total_jobs = len(df)

# Iterate through each job description and search for skill mentions.
# We use regex with word boundaries (\b) to match whole words only, and re.IGNORECASE
# for case-insensitive matching to catch variations like "python", "PYTHON", "Python", etc.
for idx, row in df.iterrows():
    # Get the description, handling NaN values by replacing with empty string
    description = str(row['description']).lower() if pd.notna(row['description']) else ''
    
    # Also include job title in the search for better coverage
    job_title = str(row['job_title']).lower() if pd.notna(row['job_title']) else ''
    
    combined_text = description + ' ' + job_title
    
    # Search for each skill in the combined text
    for skill in skills_to_find:
        # Build a regex pattern for whole-word matching.
        # Use a special, stricter pattern for the single-letter skill 'R'
        # to avoid matching the letter 'r' inside ordinary words.
        if skill.lower() == 'r':
            # Match 'R' as a standalone term only, not as part of another word.
            pattern = r'\br\b'
        elif skill.lower() == 'power bi':
            # Allow any whitespace between Power and BI (e.g. 'Power BI', 'Power  BI')
            pattern = r'\bpower\s+bi\b'
        elif skill.lower() == 'machine learning':
            pattern = r'\bmachine\s+learning\b'
        else:
            # Default: whole-word matching using word boundaries
            pattern = r'\b' + re.escape(skill) + r'\b'

        # Count matches (case-insensitive). We treat a job as requiring a
        # skill if the skill appears at least once in the job text.
        matches = len(re.findall(pattern, combined_text, re.IGNORECASE))
        if matches > 0:
            skill_counts[skill] += 1

# Create a DataFrame from the skill counts
results = pd.DataFrame([
    {
        'skill': skill,
        'count': count,
        'percentage': round((count / total_jobs) * 100, 2)
    }
    for skill, count in skill_counts.items()
])

# Sort by count in descending order to show most demanded skills first
results = results.sort_values('count', ascending=False).reset_index(drop=True)

# Save results to CSV
results.to_csv('DATA/CLEANED/skill_demand.csv', index=False)

# Print results summary
print("=" * 60)
print("SKILL DEMAND ANALYSIS - TOP 15 SKILLS")
print("=" * 60)
print(f"\nTotal jobs analyzed: {total_jobs}\n")
print(f"{'Rank':<6} {'Skill':<20} {'Count':<10} {'Percentage':<12}")
print("-" * 60)

# Display top 15 skills
for idx, row in results.head(15).iterrows():
    print(f"{idx + 1:<6} {row['skill']:<20} {row['count']:<10} {row['percentage']:.2f}%")

print("\n" + "=" * 60)
print(f"Full results saved to: DATA/CLEANED/skill_demand.csv")
print("=" * 60)
