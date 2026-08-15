import pandas as pd


class IssueReport:

    def __init__(self, issues, outliers):
        self.issues = issues
        self.outliers = outliers

    def generate(self):

        records = []

        # =========================
        # NORMAL VALIDATION ISSUES
        # =========================

        for issue in self.issues:

            records.append({
                "row": issue["row"],
                "column": issue["column"],
                "value": issue["value"],
                "issue": issue["issue"],
                "severity": issue["severity"],
                "source": "Rule Validation"
            })

        # =========================
        # STATISTICAL OUTLIERS
        # =========================

        for outlier in self.outliers:

            values = outlier["values"]

            # Convert multiple column values into readable text
            value_text = "; ".join(
                f"{column}={value}"
                for column, value in values.items()
            )

            records.append({
                "row": outlier["row"],
                "column": ", ".join(
                    outlier["columns"]
                ),
                "value": value_text,
                "issue": outlier["issue"],
                "severity": outlier["severity"],
                "source": "Isolation Forest"
            })

        return pd.DataFrame(records)