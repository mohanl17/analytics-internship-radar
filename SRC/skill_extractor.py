import pandas as pd

# Skills we want to detect
skills = [
    "python",
    "sql",
    "excel",
    "tableau",
    "power bi",
    "java",
    "aws",
    "api",
    "data visualization"
]

# Sample internship postings
sample_jobs = [
    "Looking for a Data Analyst Intern with Python, SQL and Tableau experience.",
    "Business Analyst Intern skilled in Excel and Power BI.",
    "Product Analyst Intern with SQL and Python.",
    "Data Analytics Intern with Excel and Data Visualization skills."
]

skill_counts = {}

for job in sample_jobs:
    text = job.lower()

    for skill in skills:
        if skill in text:
            skill_counts[skill] = skill_counts.get(skill, 0) + 1

print("Top Skills Found:")
print(skill_counts)