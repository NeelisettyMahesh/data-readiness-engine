import pandas as pd
import json

from profiler import profile_dataset
from validator import DataValidator
from rules import RequiredRule, RangeRule, UniqueRule, RegexRule
from transformer import DataTransformer
from quality_report import QualityReport
from outlier_detector import OutlierDetector
from issue_report import IssueReport
from database import DatabaseManager
from sql_queries import QualityAnalytics

file_path = "data/raw/customers.csv"


# =========================
# STEP 1: PROFILE DATASET
# =========================

df = profile_dataset(file_path)


# =========================
# STEP 2: SAFE TRANSFORMATIONS
# =========================

transformer = DataTransformer(df)

# Remove exact duplicate rows
transformer.remove_duplicate_rows()

# Fill missing numerical values using median
transformer.fill_missing_numeric("age")
transformer.fill_missing_numeric("salary")

cleaned_df = transformer.get_data()


# =========================
# STEP 3: OUTLIER DETECTION
# =========================

outlier_detector = OutlierDetector(cleaned_df)

outliers = outlier_detector.detect()

print("\n===== STATISTICAL OUTLIERS =====")

for outlier in outliers:
    print(outlier)


# =========================
# STEP 4: DEFINE VALIDATION RULES
# =========================

rules = [

    # Required fields
    RequiredRule("age"),
    RequiredRule("email"),
    RequiredRule("salary"),

    # Range validation
    RangeRule(
        "age",
        minimum=0,
        maximum=120
    ),

    RangeRule(
        "salary",
        minimum=0
    ),

    # Unique customer ID
    UniqueRule("customer_id"),

    # Email format
    RegexRule(
        "email",
        r"^[\w\.-]+@[\w\.-]+\.\w+$",
        "Invalid email format"
    )
]


# =========================
# STEP 5: VALIDATE DATASET
# =========================

validator = DataValidator(
    cleaned_df,
    rules
)

issues = validator.validate()

print("\n===== VALIDATION ISSUES =====")

for issue in issues:
    print(issue)


# =========================
# STEP 6: CLASSIFY ROWS
# =========================

rejected_df, review_df = transformer.classify_rows(
    issues,
    outliers
)

cleaned_df = transformer.get_data()


# =========================
# STEP 7: QUALITY REPORT
# =========================

report_generator = QualityReport(
    df,
    cleaned_df,
    rejected_df,
    review_df,
    issues,
    outliers
)

report = report_generator.generate_report()


# =========================
# STEP 8: ISSUE REPORT
# =========================

issue_report_generator = IssueReport(
    issues,
    outliers
)

issue_report = issue_report_generator.generate()
# =========================
# SQL DATABASE
# =========================

database = DatabaseManager()

database.create_tables()

run_id = database.insert_quality_run(report)

database.insert_issues(
    run_id,
    issue_report
)
# =========================
# SQL ANALYTICS
# =========================

analytics = QualityAnalytics()

print("\n===== QUALITY HISTORY =====")

history = analytics.get_run_history()

for row in history:
    print(row)


print("\n===== ISSUE SUMMARY =====")

issue_summary = analytics.get_issue_summary()

for row in issue_summary:
    print(row)


print("\n===== ISSUE SOURCE SUMMARY =====")

source_summary = analytics.get_source_summary()

for row in source_summary:
    print(row)


print("\n===== LATEST QUALITY RUN =====")

latest_run = analytics.get_latest_run()

print(latest_run)
print("\n===== DATABASE =====")
print(f"Quality run saved with ID: {run_id}")

# =========================
# STEP 9: DISPLAY QUALITY REPORT
# =========================

print("\n===== QUALITY REPORT =====")

for key, value in report["metrics"].items():
    print(f"{key}: {value}")

print(
    f"\nREADINESS SCORE: "
    f"{report['readiness_score']}/100"
)

print(
    f"STATUS: "
    f"{report['status']}"
)


# =========================
# STEP 10: DISPLAY REJECTED DATA
# =========================

print("\n===== REJECTED DATA =====")
print(rejected_df)


# =========================
# STEP 11: DISPLAY REVIEW DATA
# =========================

print("\n===== REVIEW DATA =====")
print(review_df)


# =========================
# STEP 12: DISPLAY CLEANED DATA
# =========================

print("\n===== FINAL CLEANED DATA =====")
print(cleaned_df)


# =========================
# STEP 13: DISPLAY TRANSFORMATION LOG
# =========================

print("\n===== TRANSFORMATION LOG =====")

for log in transformer.get_logs():
    print(log)


# =========================
# STEP 14: DISPLAY ISSUE REPORT
# =========================

print("\n===== ISSUE REPORT =====")
print(issue_report)


# =========================
# STEP 15: SAVE OUTPUT FILES
# =========================

# Cleaned data
cleaned_df.to_csv(
    "output/cleaned_data.csv",
    index=False
)


# Review data
review_df.to_csv(
    "output/review_data.csv",
    index=False
)


# Rejected data
rejected_df.to_csv(
    "output/rejected_data.csv",
    index=False
)


# Transformation log
pd.DataFrame(
    transformer.get_logs()
).to_csv(
    "output/transformation_log.csv",
    index=False
)


# Issue report
issue_report.to_csv(
    "output/issue_report.csv",
    index=False
)


# =========================
# STEP 16: SAVE QUALITY REPORT
# =========================

with open(
    "output/quality_report.json",
    "w"
) as file:

    json.dump(
        report,
        file,
        indent=4,
        default=str
    )


# =========================
# STEP 17: CONFIRM FILES
# =========================

print("\n===== FILES SAVED =====")

print("cleaned_data.csv")
print("review_data.csv")
print("rejected_data.csv")
print("transformation_log.csv")
print("issue_report.csv")
print("quality_report.json")