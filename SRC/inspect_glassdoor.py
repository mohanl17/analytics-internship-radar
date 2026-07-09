import pandas as pd

df = pd.read_csv("DATA/archive/glassdoor.csv", low_memory=False)

print("=" * 60)
print("GLASSDOOR DATASET INSPECTION")
print("=" * 60)

print(f"Rows: {len(df)}")
print(f"Columns: {len(df.columns)}")

categories = {
    "title": ["title"],
    "company": ["company", "empname", "employer"],
    "salary": ["salary", "pay"],
    "location": ["location"],
    "description": ["description", "jobdescription"],
    "industry": ["industry"],
    "rating": ["rating"],
    "skills": ["skill"]
}

print("\nUseful columns found:")
print("-" * 60)

useful_columns = []

for category, keywords in categories.items():
    matches = [
        col for col in df.columns
        if any(keyword.lower() in col.lower() for keyword in keywords)
    ]

    print(f"\n{category.upper()}:")
    if matches:
        for col in matches:
            print(f"  - {col}")
            useful_columns.append(col)
    else:
        print("  None found")

useful_columns = list(dict.fromkeys(useful_columns))

print("\nFirst row preview for useful columns:")
print("-" * 60)

preview = df[useful_columns].head(1).T
print(preview.to_string())