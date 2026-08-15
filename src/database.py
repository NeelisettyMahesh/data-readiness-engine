import sqlite3
import os

class DatabaseManager:

    def __init__(self, db_path="output/data_quality.db"):
        self.db_path = db_path

        directory = os.path.dirname(self.db_path)

        if directory:
            os.makedirs(directory, exist_ok=True)

    def connect(self):
        return sqlite3.connect(self.db_path)

    # =========================
    # CREATE TABLES
    # =========================

    def create_tables(self):

        connection = self.connect()
        cursor = connection.cursor()

        # =========================
        # QUALITY RUNS TABLE
        # =========================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quality_runs (

                run_id INTEGER PRIMARY KEY AUTOINCREMENT,

                run_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                total_rows INTEGER,
                total_columns INTEGER,

                missing_rate REAL,
                duplicate_rate REAL,

                high_issues INTEGER,
                critical_issues INTEGER,
                medium_issues INTEGER,
                low_issues INTEGER,

                statistical_outliers INTEGER,

                cleaned_rows INTEGER,
                review_rows INTEGER,
                rejected_rows INTEGER,

                readiness_score REAL,
                status TEXT
            )
        """)

        # =========================
        # QUALITY ISSUES TABLE
        # =========================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quality_issues (

                issue_id INTEGER PRIMARY KEY AUTOINCREMENT,

                run_id INTEGER,

                row_number INTEGER,
                column_name TEXT,

                value TEXT,
                issue TEXT,
                severity TEXT,
                source TEXT,

                FOREIGN KEY (run_id)
                    REFERENCES quality_runs(run_id)
            )
        """)

        connection.commit()
        connection.close()


    # =========================
    # INSERT QUALITY RUN
    # =========================

    def insert_quality_run(self, report):

        connection = self.connect()
        cursor = connection.cursor()

        metrics = report["metrics"]

        cursor.execute("""
            INSERT INTO quality_runs (

                total_rows,
                total_columns,
                missing_rate,
                duplicate_rate,

                high_issues,
                critical_issues,
                medium_issues,
                low_issues,

                statistical_outliers,

                cleaned_rows,
                review_rows,
                rejected_rows,

                readiness_score,
                status

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (

            metrics["total_rows"],
            metrics["total_columns"],

            metrics["missing_rate"],
            metrics["duplicate_rate"],

            metrics["high_issues"],
            metrics["critical_issues"],
            metrics["medium_issues"],
            metrics["low_issues"],

            metrics["statistical_outliers"],

            metrics["cleaned_rows"],
            metrics["review_rows"],
            metrics["rejected_rows"],

            report["readiness_score"],
            report["status"]
        ))

        run_id = cursor.lastrowid

        connection.commit()
        connection.close()

        return run_id


    # =========================
    # INSERT ISSUES
    # =========================

    def insert_issues(self, run_id, issue_report):

        connection = self.connect()
        cursor = connection.cursor()

        for _, issue in issue_report.iterrows():

            cursor.execute("""
                INSERT INTO quality_issues (

                    run_id,
                    row_number,
                    column_name,
                    value,
                    issue,
                    severity,
                    source

                )

                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (

                run_id,
                int(issue["row"]),
                str(issue["column"]),
                str(issue["value"]),
                str(issue["issue"]),
                str(issue["severity"]),
                str(issue["source"])
            ))

        connection.commit()
        connection.close()


    # =========================
    # GET ALL QUALITY RUNS
    # =========================

    def get_all_runs(self):

        connection = self.connect()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                run_id,
                run_date,
                total_rows,
                total_columns,
                readiness_score,
                status,
                cleaned_rows,
                review_rows,
                rejected_rows,
                statistical_outliers
            FROM quality_runs
            ORDER BY run_id DESC
        """)

        rows = cursor.fetchall()

        connection.close()

        results = []

        for row in rows:

            results.append({
                "run_id": row[0],
                "run_date": row[1],
                "total_rows": row[2],
                "total_columns": row[3],
                "readiness_score": row[4],
                "status": row[5],
                "cleaned_rows": row[6],
                "review_rows": row[7],
                "rejected_rows": row[8],
                "statistical_outliers": row[9]
            })

        return results


    # =========================
    # GET SINGLE RUN
    # =========================

    def get_run(self, run_id):

        connection = self.connect()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                run_id,
                run_date,
                total_rows,
                total_columns,
                missing_rate,
                duplicate_rate,
                high_issues,
                critical_issues,
                medium_issues,
                low_issues,
                statistical_outliers,
                cleaned_rows,
                review_rows,
                rejected_rows,
                readiness_score,
                status
            FROM quality_runs
            WHERE run_id = ?
        """, (run_id,))

        row = cursor.fetchone()

        connection.close()

        if row is None:
            return None

        return {
            "run_id": row[0],
            "run_date": row[1],
            "total_rows": row[2],
            "total_columns": row[3],
            "missing_rate": row[4],
            "duplicate_rate": row[5],
            "high_issues": row[6],
            "critical_issues": row[7],
            "medium_issues": row[8],
            "low_issues": row[9],
            "statistical_outliers": row[10],
            "cleaned_rows": row[11],
            "review_rows": row[12],
            "rejected_rows": row[13],
            "readiness_score": row[14],
            "status": row[15]
        }


    # =========================
    # GET ISSUES FOR A RUN
    # =========================

    def get_issues(self, run_id):

        connection = self.connect()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                issue_id,
                row_number,
                column_name,
                value,
                issue,
                severity,
                source
            FROM quality_issues
            WHERE run_id = ?
            ORDER BY issue_id
        """, (run_id,))

        rows = cursor.fetchall()

        connection.close()

        results = []

        for row in rows:

            results.append({
                "issue_id": row[0],
                "row": row[1],
                "column": row[2],
                "value": row[3],
                "issue": row[4],
                "severity": row[5],
                "source": row[6]
            })

        return results