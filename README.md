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
