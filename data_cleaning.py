"""
Data Cleaning Project: Data Science Jobs (Glassdoor)

Cleans and standardizes a raw, scraped Glassdoor Data Science jobs dataset:
- Removes exact duplicate rows
- Standardizes job titles via regex pattern matching
- Extracts numeric salary ranges and computes an average salary estimate
- Replaces placeholder '-1' values with the string 'UNKNOWN' across relevant columns
- Casts columns to appropriate dtypes (category, float32)
- Strips embedded rating values from company names

Input:  Uncleaned_DS_jobs.csv
Output: cleaned_DS_jobs.csv
"""

import re
import pandas as pd
import numpy as np


def load_data(path: str) -> pd.DataFrame:
    """Load the raw CSV and drop the redundant index column."""
    df = pd.read_csv(path)
    if "index" in df.columns:
        df.drop("index", axis=1, inplace=True)
    return df


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Remove exact duplicate rows."""
    return df.drop_duplicates()


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Lowercase column names and replace spaces with underscores."""
    df.columns = df.columns.str.lower().str.replace(" ", "_")
    return df


def clean_job_title(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize inconsistent job title formatting."""
    df["job_title"] = (
        df["job_title"].str
        # Move trailing ", Sr" to a leading "Sr."
        .replace(r"(^.*),\s*(Sr)\s*$", r"\2. \1", regex=True).str
        # Ensure "Sr" always includes a period
        .replace(r"(^Sr)(?:\.)?\s*(.*)\s*$", r"\1. \2", regex=True).str
        # Convert trailing ", Senior" to a leading "Sr."
        .replace(r"(^.*),\s*(Senior)", r"Sr. \1", regex=True).str
        # Correct typo "Say" -> "Sr."
        .replace(r"(^Say)\s*(.*)", r"Sr. \2", regex=True).str
        # Handle titles ending with ", Sr."
        .replace(r"(^.*),\s*(Sr\.)", r"\2 \1", regex=True).str
        # Remove trailing numerical job level codes, e.g. "3 (718)"
        .replace(r"\s*\d\s*\(\d+\)\s*$", "", regex=True)
        # Replace full word "Senior" with "Sr."
        .replace(r"\bSenior\b", "Sr.", regex=True).str
        # Remove brackets around "Sr."
        .replace(r"\(Sr\.\)", "Sr.", regex=True).str
        # Remove trailing hyphens
        .replace(r"\s*-\s*$", "", regex=True).str
        .strip()
    )
    return df


def clean_salary_estimate(df: pd.DataFrame) -> pd.DataFrame:
    """Strip the '(Glassdoor est.)' suffix and derive min/max/average salary."""
    df["salary_estimate"] = df["salary_estimate"].str.replace(
        r"(^.*)\s*\(.*\)\s*$", r"\1", regex=True
    )

    extracted = df["salary_estimate"].str.extract(
        r"\$(?P<min_salary>\d+)[Kk]?\s*-\s*\$(?P<max_salary>\d+)[Kk]?"
    )
    df["average_salary_estimate"] = extracted.astype("float").mean(axis=1)
    df["average_salary_estimate"] = df["average_salary_estimate"].astype(str) + "K"

    # Move average_salary_estimate next to salary_estimate
    moved_column = df.pop("average_salary_estimate")
    df.insert(2, "average_salary_estimate", moved_column)

    df["salary_estimate"] = df["salary_estimate"].astype("category")
    return df


def clean_rating(df: pd.DataFrame) -> pd.DataFrame:
    """Replace placeholder -1 ratings with UNKNOWN and cast to object."""
    df["rating"] = df["rating"].apply(lambda x: 'UNKNOWN' if x == -1 else x)
    df["rating"] = df["rating"].astype("object")
    return df


def clean_company_name(df: pd.DataFrame) -> pd.DataFrame:
    """Remove embedded rating values appended to company names (e.g. 'Name\\n3.5')."""
    df["company_name"] = df["company_name"].str.replace(
        r"(\n\d+\.\d+)$", "", regex=True
    )
    return df


def replace_placeholder_with_unknown(df: pd.DataFrame, columns: list) -> pd.DataFrame:
    """Replace '-1' / -1 placeholder values with the string 'UNKNOWN' for the given columns."""
    for col in columns:
        df[col] = df[col].apply(
            lambda x: "UNKNOWN" if x in (-1, "-1") else x
        )
    return df


def cast_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    """Cast columns to appropriate dtypes for memory efficiency and correctness."""
    categorical_cols = ["size", "type_of_ownership", "industry", "sector", "revenue"]
    for col in categorical_cols:
        df[col] = df[col].astype("category")

    return df


def clean_data(path: str) -> pd.DataFrame:
    """Run the full cleaning pipeline and return the cleaned DataFrame."""
    df = load_data(path)
    df = remove_duplicates(df)
    df = clean_column_names(df)
    df = clean_job_title(df)
    df = clean_salary_estimate(df)
    df = clean_rating(df)
    df = clean_company_name(df)

    df = replace_placeholder_with_unknown(
        df,
        [
            "headquarters",
            "size",
            "founded",
            "type_of_ownership",
            "industry",
            "sector",
            "revenue",
            "competitors",
        ],
    )

    df = cast_dtypes(df)
    return df


def main():
    input_path = "Uncleaned_DS_jobs.csv"
    output_path = "cleaned_DS_jobs.csv"

    df = clean_data(input_path)

    print(df.info())
    df.to_csv(output_path, index=False)
    print(f"\nCleaned data saved to {output_path}")


if __name__ == "__main__":
    main()
