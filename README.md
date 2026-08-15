# Dataset Readiness & Transformation Engine

A Python-based data quality application that validates, cleans, and assesses CSV datasets before they are used for analysis or further processing.

## Overview

The Dataset Readiness & Transformation Engine analyzes CSV datasets and identifies common data-quality problems such as missing values, duplicate records, invalid values, formatting issues, and statistical outliers.

The application also performs basic data transformations, classifies records, generates quality reports, and stores previous analysis runs using SQLite.

## Features

- CSV dataset upload and analysis
- Dataset profiling
- Missing value detection
- Duplicate row detection
- Required field validation
- Range validation
- Unique value validation
- Email format validation
- Statistical outlier detection using Isolation Forest
- Duplicate removal
- Missing numeric value handling
- Row classification into cleaned, review, and rejected records
- Data quality readiness score
- Quality issue reporting
- Transformation logging
- SQLite-based storage of quality runs and issues
- Previous run history
- Downloadable output files
- Streamlit web interface
- FastAPI backend

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Pandas | Data processing |
| NumPy | Numerical operations |
| Scikit-learn | Outlier detection |
| FastAPI | Backend API |
| Streamlit | Web interface |
| SQLite | Data storage |

## Data Quality Pipeline

The application follows these steps:

```text
CSV Dataset
     |
     v
Dataset Profiling
     |
     v
Data Transformation
     |
     v
Validation Rules
     |
     v
Outlier Detection
     |
     v
Row Classification
     |
     +------------------+
     |         |        |
     v         v        v
  Cleaned   Review   Rejected
     |
     v
Quality Report
     |
     +------------------+
     |                 |
     v                 v
   SQLite        Output Files
```

### Pipeline Steps Explained

1. **Dataset Profiling:** The uploaded CSV dataset is analyzed to determine total rows, total columns, missing values, duplicate records, data types, numerical and categorical columns, and numerical statistics.

2. **Data Transformation:** Basic transformations are applied before validation, including removing duplicate rows, filling missing numeric values using the median, and logging transformation steps.

3. **Validation:** The dataset is evaluated using configurable validation rules for required fields, value ranges, unique values, and email formatting.

4. **Outlier Detection:** The Isolation Forest algorithm from Scikit-learn is used to identify statistical outliers in numerical data. Identifier columns such as `customer_id` are excluded from outlier detection.

5. **Row Classification:** Records are classified into **Cleaned**, **Review**, or **Rejected** categories based on the detected quality issues.

6. **Quality Reporting:** The system generates metrics including missing and duplicate rates, issue counts, statistical outliers, readiness score, and overall readiness status.

7. **Storage & Exports:** Analysis runs are stored in SQLite for historical tracking, while processed datasets and quality reports are saved as output files.

## Validation Rules & Examples

### Required Fields

Checks whether required fields contain missing values.

**Example:**

```text
email = None
```

**Result:**

```text
Issue: Missing required value
Severity: LOW
```

### Range Validation

Ensures numerical values fall within configured limits.

**Example:**

```text
age = -5
```

**Result:**

```text
Issue: Value below minimum
Severity: HIGH
```

**Another example:**

```text
age = 150
```

**Result:**

```text
Issue: Value above maximum
Severity: HIGH
```

### Unique Values

Checks whether columns expected to contain unique values have duplicates.

For example, `customer_id` is validated as a unique identifier.

### Email Validation

Checks whether email values follow the expected email format.

**Example:**

```text
suresh@gmail
```

**Result:**

```text
Issue: Invalid email format
Severity: MEDIUM
```

### Outlier Detection

The project uses `IsolationForest` from Scikit-learn for statistical outlier detection.

The detector:

- Selects numerical columns.
- Excludes identifier columns such as `customer_id`.
- Temporarily handles missing numerical values using median values.
- Applies Isolation Forest.
- Records rows identified as statistical outliers.

**Outlier Detection Example:**

```text
Age: -5
Salary: 45000

Issue: Statistical outlier
Severity: MEDIUM
Source: Isolation Forest
```

Outliers are reported separately from rule-validation issues.

## Row Classification & Readiness Score

After validation and outlier detection, records are classified into three categories.

| Classification | Description |
|---|---|
| Cleaned | Records that pass the required quality checks |
| Review | Records containing issues that require further inspection |
| Rejected | Records with critical quality issues |

### Readiness Assessment

The application calculates a readiness score from 0 to 100.

**Example:**

```text
Readiness Score: 86.82 / 100
Status: READY WITH WARNINGS
```

For a clean dataset:

```text
Readiness Score: 100 / 100
Status: READY
```

The score provides a quick indication of whether the dataset is suitable for further processing.

## Project Structure

```text
data_readiness_engine/
│
├── data/
│   └── raw/
│       ├── customers.csv
│       ├── test.csv
│       ├── test_clean.csv
│       └── test_mixed.csv
│
├── frontend/
│   └── app.py
│
├── output/
│   └── runs/
│
├── src/
│   ├── __init__.py
│   ├── api.py
│   ├── database.py
│   ├── issue_report.py
│   ├── main.py
│   ├── outlier_detector.py
│   ├── profiler.py
│   ├── quality_report.py
│   ├── rules.py
│   ├── sql_queries.py
│   ├── transformer.py
│   └── validator.py
│
├── .streamlit/
│   └── config.toml
│
├── .gitignore
├── requirements.txt
└── README.md
```

## Main Components

- **`profiler.py`**: Loads and profiles the uploaded dataset.
- **`transformer.py`**: Handles data transformations such as duplicate removal and missing numeric value handling.
- **`rules.py`**: Contains the validation rule implementations.
- **`validator.py`**: Runs the configured validation rules against the dataset.
- **`outlier_detector.py`**: Detects statistical outliers using Isolation Forest.
- **`issue_report.py`**: Combines validation and outlier results into a structured issue report.
- **`quality_report.py`**: Generates dataset quality metrics and the final readiness assessment.
- **`database.py`**: Handles SQLite database operations for quality runs and detected issues.
- **`api.py`**: Provides FastAPI endpoints for dataset analysis, run history, issue retrieval, and file downloads.
- **`frontend/app.py`**: Provides the Streamlit web interface for interacting with the application.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Check API status |
| GET | `/runs` | Get previous runs history |
| GET | `/runs/{run_id}` | Get specific run details |
| GET | `/runs/{run_id}/issues` | Get specific run issues |
| GET | `/runs/{run_id}/download/cleaned` | Download cleaned dataset |
| GET | `/runs/{run_id}/download/review` | Download records flagged for review |
| GET | `/runs/{run_id}/download/rejected` | Download rejected records |
| GET | `/runs/{run_id}/download/issues` | Download overall issue report |
| GET | `/runs/{run_id}/download/log` | Download transformation log |
| GET | `/runs/{run_id}/download/report` | Download quality report |

FastAPI interactive documentation:

```text
http://127.0.0.1:8000/docs
```

## Running the Project

### 1. Clone the Repository

```bash
git clone https://github.com/NeelisettyMahesh/data-readiness-engine.git
cd data-readiness-engine
```

### 2. Create and Activate Virtual Environment

```bash
python -m venv venv
```

On Windows:

```bash
venv\Scripts\activate
```

On macOS/Linux:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the Backend

```bash
uvicorn src.api:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Start the Frontend

Open a second terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/app.py
```

The Streamlit interface will open in the browser.

## Using the Application

1. Open the Streamlit application.
2. Upload a CSV dataset.
3. Click **Analyze Dataset**.
4. The application performs profiling, transformation, validation, outlier detection, classification, and quality assessment.
5. Review the readiness score, dataset metrics, quality issues, issue severity, row classification, and previous runs.
6. Download the generated output files if required.

## Output Files

Each analysis run generates output files inside its run-specific directory:

```text
output/
└── runs/
    └── <run_id>/
        ├── cleaned_data.csv
        ├── review_data.csv
        ├── rejected_data.csv
        ├── issue_report.csv
        ├── transformation_log.csv
        └── quality_report.json
```

- **`cleaned_data.csv`** — Contains records classified as cleaned.
- **`review_data.csv`** — Contains records that require further inspection.
- **`rejected_data.csv`** — Contains records classified as rejected.
- **`issue_report.csv`** — Contains detected data-quality issues.
- **`transformation_log.csv`** — Contains the transformations applied during processing.
- **`quality_report.json`** — Contains the final dataset-quality metrics and readiness assessment.

## Database Storage

The project uses SQLite to store quality-analysis history.

### `quality_runs`

Stores information about each analysis run, including:

- Run ID
- Run date
- Total rows
- Total columns
- Missing rate
- Duplicate rate
- Issue counts
- Statistical outliers
- Cleaned rows
- Review rows
- Rejected rows
- Readiness score
- Status

### `quality_issues`

Stores individual detected issues, including:

- Issue ID
- Run ID
- Row number
- Column name
- Value
- Issue description
- Severity
- Source

## Sample Results

For a dataset containing quality problems, the system can produce results such as:

```text
Total Rows: 11
Total Columns: 6
Missing Rate: 4.55%
Duplicate Rate: 9.09%
High Issues: 3
Medium Issues: 2
Low Issues: 1
Statistical Outliers: 3
Cleaned Rows: 6
Review Rows: 1
Rejected Rows: 3
Readiness Score: 86.82
Status: READY WITH WARNINGS
```

For a clean dataset:

```text
Total Rows: 3
Total Columns: 6
Missing Cells: 0
Duplicate Rows: 0
Validation Issues: 0
Outliers: 0
Readiness Score: 100
Status: READY
```

## Testing

The repository contains sample datasets for testing different scenarios:

- `customers.csv`
- `test.csv`
- `test_clean.csv`
- `test_mixed.csv`

These datasets can be uploaded through the Streamlit interface to test validation, transformation, classification, outlier detection, and quality reporting.

## Git Ignore

Runtime-generated files such as the following are excluded from version control:

```text
venv/
__pycache__/
output/runs/
output/data_quality.db
```

This keeps generated runtime data and the virtual environment out of the repository.

## Future Improvements

Possible future improvements include:

- Support for additional file formats such as JSON, Parquet, and Excel
- More configurable validation rules
- Additional data-quality metrics
- Advanced outlier detection strategies
- API authentication
- Cloud deployment
- CI/CD integration
- Automated testing
- Support for larger datasets

## Purpose

This project demonstrates a practical data-quality workflow for improving dataset reliability before data is passed to downstream analytics, machine-learning, or business-processing systems.

It combines data processing, validation, transformation, statistical analysis, API development, database storage, and a web interface into a single application.

## Author

**Mahesh Neelisetty**

GitHub: [@NeelisettyMahesh](https://github.com/NeelisettyMahesh)
