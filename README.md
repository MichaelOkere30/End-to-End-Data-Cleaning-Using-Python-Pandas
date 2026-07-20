# End-to-End Data Cleaning Using Python & Pandas

## Overview
This project cleans and standardizes a messy dataset of 672 Data Science job listings scraped from Glassdoor (`Uncleaned_DS_jobs.csv`). The raw data contains inconsistent job titles, embedded rating values, placeholder codes for missing data, and mixed data types — all typical of real-world scraped data. The goal is to produce an analysis-ready dataset with clean columns, correct types, and consistent formatting.

## Tools Used
- Python
- pandas
- NumPy
- re (regex)

## Dataset
- **Source file:** `Uncleaned_DS_jobs.csv`
- **Rows:** 672
- **Columns:** 14 (original) → 15 (after cleaning, with `average_salary_estimate` added)

## Cleaning Steps

1. **Dropped redundant index column** left over from the original export.

2. **Standardized column names** — converted to lowercase and replaced spaces with underscores (e.g. `Job Title` → `job_title`).

3. **Cleaned `job_title`** using regex pattern matching to normalize inconsistent formatting, including:
   - Standardizing all "Senior" variants (`Senior`, `Sr`, `Sr.`, `(Sr.)`, trailing `, Sr`) to a single `Sr.` prefix
   - Removing trailing numerical job codes (e.g. `Data Scientist 3 (718)` → `Data Scientist`)
   - Moving trailing suffixes to leading prefixes (e.g. `Health Plan Data Analyst, Sr` → `Sr. Health Plan Data Analyst`)
   - Fixing typos and removing stray trailing hyphens

4. **Cleaned `salary_estimate`**:
   - Stripped the `(Glassdoor est.)` suffix
   - Extracted `min_salary` and `max_salary` using regex capture groups
   - Created a new `average_salary_estimate` column (mean of min/max) and inserted it after `salary_estimate`

5. **Cleaned `rating`**:
   - Replaced placeholder `-1` values with `0`
   - Cast to `float32`

6. **Cleaned `company_name`**:
   - Removed embedded rating values appended via `\n` (e.g. `Healthfirst\n3.1` → `Healthfirst`)

7. **Cleaned `headquarters`, `size`, `founded`, `type_of_ownership`, `industry`, `sector`, `revenue`, `competitors`**:
   - Replaced placeholder `-1` values with `NaN` across all of these columns
   - Cast low-cardinality categorical columns (`size`, `type_of_ownership`, `industry`, `sector`, `revenue`) to pandas `category` dtype for memory efficiency
   - Cast `founded` to a nullable integer type (`Int32`)

## Result
A cleaned dataset with:
- Consistent, analysis-ready job titles
- Numeric salary fields (min, max, and average) instead of a single text range
- Proper missing-value handling (`NaN` instead of `-1` placeholders) across 8 columns
- Appropriate dtypes (`category`, `float32`, `Int32`) reducing memory footprint from the original all-object layout

## Next Steps
- Handle missing values in `headquarters`, `size`, `founded`, `type_of_ownership`, `industry`, `sector`, `revenue`, and `competitors`
- Parse `location` and `headquarters` into separate city/state columns
- Extract structured fields (e.g. required skills, years of experience) from `job_description`
- Exploratory data analysis on salary by role, sector, and company size

## Files
- `Uncleaned_DS_jobs.csv` — raw input data
- End-to-End Data Cleaning notebook — step-by-step pandas/regex cleaning pipeline
- `data_cleaning.py` — modular Python script version of the cleaning pipeline
- `cleaned_ds_jobs.csv` — clean output data
- `.gitignore` — excludes cache, environment, and IDE files from version control
- `README.md` — this file
