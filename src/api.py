from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse

import tempfile
import os
import json
import pandas as pd

from .profiler import profile_dataset
from .validator import DataValidator
from .rules import (
    RequiredRule,
    RangeRule,
    UniqueRule,
    RegexRule
)
from .transformer import DataTransformer
from .quality_report import QualityReport
from .outlier_detector import OutlierDetector
from .issue_report import IssueReport
from .database import DatabaseManager


# =========================================================
# CREATE FASTAPI APP
# =========================================================

app = FastAPI(
    title="Intelligent Data Quality Engine",
    description="API for validating, cleaning and assessing dataset quality",
    version="1.0"
)


# =========================================================
# HOME ENDPOINT
# =========================================================

@app.get("/")
def home():

    return {
        "message": "Intelligent Data Quality Engine API",
        "status": "running"
    }


# =========================================================
# GET ALL QUALITY RUNS
# =========================================================

@app.get("/runs")
def get_runs():

    database = DatabaseManager()

    database.create_tables()

    runs = database.get_all_runs()

    return {
        "total_runs": len(runs),
        "runs": runs
    }


# =========================================================
# GET SINGLE QUALITY RUN
# =========================================================

@app.get("/runs/{run_id}")
def get_run(run_id: int):

    database = DatabaseManager()

    database.create_tables()

    run = database.get_run(run_id)

    if run is None:

        raise HTTPException(
            status_code=404,
            detail=f"Quality run {run_id} not found"
        )

    return run


# =========================================================
# GET ISSUES FOR A RUN
# =========================================================

@app.get("/runs/{run_id}/issues")
def get_run_issues(run_id: int):

    database = DatabaseManager()

    database.create_tables()

    run = database.get_run(run_id)

    if run is None:

        raise HTTPException(
            status_code=404,
            detail=f"Quality run {run_id} not found"
        )

    issues = database.get_issues(run_id)

    return {
        "run_id": run_id,
        "total_issues": len(issues),
        "issues": issues
    }


# =========================================================
# DOWNLOAD CLEANED DATA
# =========================================================

@app.get("/runs/{run_id}/download/cleaned")
def download_cleaned_data(run_id: int):

    file_path = os.path.join(
        "output",
        "runs",
        str(run_id),
        "cleaned_data.csv"
    )

    if not os.path.exists(file_path):

        raise HTTPException(
            status_code=404,
            detail="Cleaned data not found for this run"
        )

    return FileResponse(
        path=file_path,
        filename="cleaned_data.csv",
        media_type="text/csv"
    )


# =========================================================
# DOWNLOAD REVIEW DATA
# =========================================================

@app.get("/runs/{run_id}/download/review")
def download_review_data(run_id: int):

    file_path = os.path.join(
        "output",
        "runs",
        str(run_id),
        "review_data.csv"
    )

    if not os.path.exists(file_path):

        raise HTTPException(
            status_code=404,
            detail="Review data not found for this run"
        )

    return FileResponse(
        path=file_path,
        filename="review_data.csv",
        media_type="text/csv"
    )


# =========================================================
# DOWNLOAD REJECTED DATA
# =========================================================

@app.get("/runs/{run_id}/download/rejected")
def download_rejected_data(run_id: int):

    file_path = os.path.join(
        "output",
        "runs",
        str(run_id),
        "rejected_data.csv"
    )

    if not os.path.exists(file_path):

        raise HTTPException(
            status_code=404,
            detail="Rejected data not found for this run"
        )

    return FileResponse(
        path=file_path,
        filename="rejected_data.csv",
        media_type="text/csv"
    )


# =========================================================
# DOWNLOAD ISSUE REPORT
# =========================================================

@app.get("/runs/{run_id}/download/issues")
def download_issue_report(run_id: int):

    file_path = os.path.join(
        "output",
        "runs",
        str(run_id),
        "issue_report.csv"
    )

    if not os.path.exists(file_path):

        raise HTTPException(
            status_code=404,
            detail="Issue report not found for this run"
        )

    return FileResponse(
        path=file_path,
        filename="issue_report.csv",
        media_type="text/csv"
    )


# =========================================================
# DOWNLOAD TRANSFORMATION LOG
# =========================================================

@app.get("/runs/{run_id}/download/log")
def download_transformation_log(run_id: int):

    file_path = os.path.join(
        "output",
        "runs",
        str(run_id),
        "transformation_log.csv"
    )

    if not os.path.exists(file_path):

        raise HTTPException(
            status_code=404,
            detail="Transformation log not found for this run"
        )

    return FileResponse(
        path=file_path,
        filename="transformation_log.csv",
        media_type="text/csv"
    )


# =========================================================
# DOWNLOAD QUALITY REPORT
# =========================================================

@app.get("/runs/{run_id}/download/report")
def download_quality_report(run_id: int):

    file_path = os.path.join(
        "output",
        "runs",
        str(run_id),
        "quality_report.json"
    )

    if not os.path.exists(file_path):

        raise HTTPException(
            status_code=404,
            detail="Quality report not found for this run"
        )

    return FileResponse(
        path=file_path,
        filename="quality_report.json",
        media_type="application/json"
    )


# =========================================================
# ANALYZE DATASET
# =========================================================

@app.post("/analyze")
async def analyze_dataset(
    file: UploadFile = File(...)
):

    # =====================================================
    # CHECK FILE TYPE
    # =====================================================

    if not file.filename.lower().endswith(".csv"):

        raise HTTPException(
            status_code=400,
            detail="Only CSV files are supported"
        )


    # =====================================================
    # SAVE UPLOADED FILE TEMPORARILY
    # =====================================================

    contents = await file.read()

    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".csv"
    ) as temp_file:

        temp_file.write(contents)

        temp_path = temp_file.name


    try:

        # =================================================
        # LOAD DATASET
        # =================================================

        df = profile_dataset(temp_path)


        # =================================================
        # TRANSFORM DATA
        # =================================================

        transformer = DataTransformer(df)

        transformer.remove_duplicate_rows()

        transformer.fill_missing_numeric("age")
        transformer.fill_missing_numeric("salary")

        cleaned_df = transformer.get_data()


        # =================================================
        # OUTLIER DETECTION
        # =================================================

        outlier_detector = OutlierDetector(
            cleaned_df
        )

        outliers = outlier_detector.detect()


        # =================================================
        # VALIDATION RULES
        # =================================================

        rules = [

            # Required fields

            RequiredRule("age"),

            RequiredRule("email"),

            RequiredRule("salary"),


            # Age range

            RangeRule(
                "age",
                minimum=0,
                maximum=120
            ),


            # Salary validation

            RangeRule(
                "salary",
                minimum=0
            ),


            # Customer ID uniqueness

            UniqueRule(
                "customer_id"
            ),


            # Email validation

            RegexRule(
                "email",
                r"^[\w\.-]+@[\w\.-]+\.\w+$",
                "Invalid email format"
            )
        ]


        # =================================================
        # VALIDATE DATASET
        # =================================================

        validator = DataValidator(
            cleaned_df,
            rules
        )

        issues = validator.validate()


        # =================================================
        # CLASSIFY ROWS
        # =================================================

        rejected_df, review_df = transformer.classify_rows(
            issues,
            outliers
        )

        cleaned_df = transformer.get_data()


        # =================================================
        # QUALITY REPORT
        # =================================================

        report_generator = QualityReport(
            df,
            cleaned_df,
            rejected_df,
            review_df,
            issues,
            outliers
        )

        report = report_generator.generate_report()


        # =================================================
        # ISSUE REPORT
        # =================================================

        issue_report_generator = IssueReport(
            issues,
            outliers
        )

        issue_report = issue_report_generator.generate()


        # =================================================
        # DATABASE
        # =================================================

        database = DatabaseManager()

        database.create_tables()

        run_id = database.insert_quality_run(
            report
        )

        database.insert_issues(
            run_id,
            issue_report
        )


        # =================================================
        # CREATE RUN OUTPUT DIRECTORY
        # =================================================

        run_output_dir = os.path.join(
            "output",
            "runs",
            str(run_id)
        )

        os.makedirs(
            run_output_dir,
            exist_ok=True
        )


        # =================================================
        # SAVE CLEANED DATA
        # =================================================

        cleaned_df.to_csv(
            os.path.join(
                run_output_dir,
                "cleaned_data.csv"
            ),
            index=False
        )


        # =================================================
        # SAVE REVIEW DATA
        # =================================================

        review_df.to_csv(
            os.path.join(
                run_output_dir,
                "review_data.csv"
            ),
            index=False
        )


        # =================================================
        # SAVE REJECTED DATA
        # =================================================

        rejected_df.to_csv(
            os.path.join(
                run_output_dir,
                "rejected_data.csv"
            ),
            index=False
        )


        # =================================================
        # SAVE ISSUE REPORT
        # =================================================

        issue_report.to_csv(
            os.path.join(
                run_output_dir,
                "issue_report.csv"
            ),
            index=False
        )


        # =================================================
        # SAVE TRANSFORMATION LOG
        # =================================================

        pd.DataFrame(
            transformer.get_logs()
        ).to_csv(
            os.path.join(
                run_output_dir,
                "transformation_log.csv"
            ),
            index=False
        )


        # =================================================
        # SAVE QUALITY REPORT
        # =================================================

        with open(
            os.path.join(
                run_output_dir,
                "quality_report.json"
            ),
            "w"
        ) as report_file:

            json.dump(
                report,
                report_file,
                indent=4,
                default=str
            )


        # =================================================
        # RETURN API RESPONSE
        # =================================================

        return {

            "run_id": run_id,

            "filename": file.filename,

            "quality": {

                "readiness_score":
                    report["readiness_score"],

                "status":
                    report["status"]
            },

            "metrics":
                report["metrics"],

            "rows": {

                "cleaned":
                    len(cleaned_df),

                "review":
                    len(review_df),

                "rejected":
                    len(rejected_df)
            },

            "output_directory":
                run_output_dir,

            "files": [

                "cleaned_data.csv",

                "review_data.csv",

                "rejected_data.csv",

                "issue_report.csv",

                "transformation_log.csv",

                "quality_report.json"
            ],

            "issues":
                issue_report.to_dict(
                    orient="records"
                )
        }


    finally:

        # =================================================
        # DELETE TEMPORARY FILE
        # =================================================

        if os.path.exists(temp_path):

            os.remove(temp_path)