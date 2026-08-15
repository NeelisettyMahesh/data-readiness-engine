class QualityReport:

    def __init__(self, original_df, cleaned_df, rejected_df, review_df, issues,outliers):
        self.original_df = original_df
        self.cleaned_df = cleaned_df
        self.rejected_df = rejected_df
        self.review_df = review_df
        self.issues = issues
        self.outliers=outliers

    def calculate_metrics(self):

        total_rows = len(self.original_df)

        total_cells = (
            self.original_df.shape[0] *
            self.original_df.shape[1]
        )

        statistical_outliers = len(self.outliers)

        missing_cells = self.original_df.isna().sum().sum()

        missing_rate = (
            missing_cells / total_cells
            if total_cells
            else 0
        )

        duplicate_rows = self.original_df.duplicated().sum()

        duplicate_rate = (
            duplicate_rows / total_rows
            if total_rows
            else 0
        )

        high_issues = sum(
            1 for issue in self.issues
            if issue["severity"] == "HIGH"
        )

        critical_issues = sum(
            1 for issue in self.issues
            if issue["severity"] == "CRITICAL"
        )

        medium_issues = sum(
            1 for issue in self.issues
            if issue["severity"] == "MEDIUM"
        )

        low_issues = sum(
            1 for issue in self.issues
            if issue["severity"] == "LOW"
        )

        return {
            "total_rows": total_rows,
            "total_columns": self.original_df.shape[1],
            "missing_cells": int(missing_cells),
            "missing_rate": missing_rate,
            "duplicate_rows": int(duplicate_rows),
            "duplicate_rate": duplicate_rate,
            "high_issues": high_issues,
            "critical_issues": critical_issues,
            "medium_issues": medium_issues,
            "low_issues": low_issues,
            "cleaned_rows": len(self.cleaned_df),
            "review_rows": len(self.review_df),
            "rejected_rows": len(self.rejected_df),
            "statistical_outliers": statistical_outliers
        }

    def calculate_score(self, metrics):

        score = 100

        score -= metrics["missing_rate"] * 30
        score -= metrics["duplicate_rate"] * 20

        if metrics["total_rows"] > 0:

            high_rate = (
                metrics["high_issues"] /
                metrics["total_rows"]
            )

            score -= high_rate * 30

            critical_rate = (
                metrics["critical_issues"] /
                metrics["total_rows"]
            )

            score -= critical_rate * 40

            medium_rate = (
                metrics["medium_issues"] /
                metrics["total_rows"]
            )

            score -= medium_rate * 10

        score = max(0, min(100, score))

        return round(score, 2)

    # NEW METHOD
    def get_status(self, score):

        if score >= 90:
            return "READY"

        elif score >= 75:
            return "READY WITH WARNINGS"

        elif score >= 50:
            return "NEEDS CLEANING"

        else:
            return "NOT READY"

    # UPDATED METHOD
    def generate_report(self):

        metrics = self.calculate_metrics()

        score = self.calculate_score(metrics)

        status = self.get_status(score)

        report = {
            "metrics": metrics,
            "readiness_score": score,
            "status": status
        }

        return report