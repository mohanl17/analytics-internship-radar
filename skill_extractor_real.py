"""Extract real internship skills from saved job postings.

Reads the raw internship CSV, scans title and description text for a fixed
list of analytics skills, counts occurrences, and writes a summary CSV.
"""

import os
import re
from typing import Dict, List

import pandas as pd

INPUT_PATH = os.path.join("data", "raw", "internships.csv")
OUTPUT_PATH = os.path.join("data", "cleaned", "skills_summary.csv")

SKILLS = [
    "python",
    "sql",
    "excel",
    "tableau",
    "power bi",
    "aws",
    "api",
    "machine learning",
    "statistics",
    "data visualization",
]

SKILL_PATTERNS = {
    skill: re.compile(rf"\b{re.escape(skill)}\b", flags=re.IGNORECASE)
    for skill in SKILLS
}


def load_jobs(path: str) -> pd.DataFrame:
    """Load the internship postings CSV into a pandas DataFrame."""
    return pd.read_csv(path, encoding="utf-8")


def build_text_columns(df: pd.DataFrame) -> pd.Series:
    """Combine title and description into one searchable text column."""
    title = df["title"].fillna("")
    description = df["description"].fillna("")
    return (title + " "+ description).str.lower()


def count_skill_occurrences(texts: pd.Series, patterns: Dict[str, re.Pattern]) -> Dict[str, int]:
    """Count how often each skill occurs across all title and description text."""
    skill_counts: Dict[str, int] = {skill: 0 for skill in patterns}
    for text in texts:
        for skill, pattern in patterns.items():
            matches = pattern.findall(text)
            if matches:
                skill_counts[skill] += len(matches)
    return skill_counts


def build_summary_df(skill_counts: Dict[str, int]) -> pd.DataFrame:
    """Create a pandas DataFrame from the skill count dictionary."""
    summary = pd.DataFrame(
        [{"skill": skill, "count": count} for skill, count in skill_counts.items()]
    )
    return summary.sort_values(by="count", ascending=False).reset_index(drop=True)


def save_summary(df: pd.DataFrame, path: str) -> None:
    """Save the skills summary DataFrame to a CSV file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8")


def main() -> None:
    """Execute the skill extraction pipeline."""
    jobs_df = load_jobs(INPUT_PATH)
    texts = build_text_columns(jobs_df)
    skill_counts = count_skill_occurrences(texts, SKILL_PATTERNS)

    summary_df = build_summary_df(skill_counts)
    save_summary(summary_df, OUTPUT_PATH)

    # Print the sorted top skills found in the raw internship postings.
    print("Top skills found:")
    for _, row in summary_df.iterrows():
        print(f"{row['skill']}: {row['count']}")


if __name__ == "__main__":
    main()
