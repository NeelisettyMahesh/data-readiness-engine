import sqlite3


class QualityAnalytics:

    def __init__(self, db_path="output/data_quality.db"):
        self.db_path = db_path

    def connect(self):
        return sqlite3.connect(self.db_path)

    def get_run_history(self):

        connection = self.connect()

        query = """
            SELECT
                run_id,
                run_date,
                total_rows,
                cleaned_rows,
                review_rows,
                rejected_rows,
                readiness_score,
                status
            FROM quality_runs
            ORDER BY run_id;
        """

        result = connection.execute(query).fetchall()

        connection.close()

        return result

    def get_issue_summary(self):

        connection = self.connect()

        query = """
            SELECT
                severity,
                COUNT(*) AS issue_count
            FROM quality_issues
            GROUP BY severity
            ORDER BY issue_count DESC;
        """

        result = connection.execute(query).fetchall()

        connection.close()

        return result

    def get_source_summary(self):

        connection = self.connect()

        query = """
            SELECT
                source,
                COUNT(*) AS issue_count
            FROM quality_issues
            GROUP BY source
            ORDER BY issue_count DESC;
        """

        result = connection.execute(query).fetchall()

        connection.close()

        return result

    def get_latest_run(self):

        connection = self.connect()

        query = """
            SELECT
                run_id,
                run_date,
                readiness_score,
                status,
                cleaned_rows,
                review_rows,
                rejected_rows
            FROM quality_runs
            ORDER BY run_id DESC
            LIMIT 1;
        """

        result = connection.execute(query).fetchone()

        connection.close()

        return result