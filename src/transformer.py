import pandas as pd


class DataTransformer:

    def __init__(self, df):
        self.df = df.copy()
        self.logs = []

    def remove_duplicate_rows(self):
        before = len(self.df)

        self.df = self.df.drop_duplicates()

        after = len(self.df)

        removed = before - after

        if removed > 0:
            self.logs.append({
                "operation": "Remove duplicate rows",
                "rows_affected": removed
            })

    def fill_missing_numeric(self, column):
        if column not in self.df.columns:
            return

        missing_count = self.df[column].isna().sum()

        if missing_count == 0:
            return

        median_value = self.df[column].median()

        self.df[column] = self.df[column].fillna(median_value)

        self.logs.append({
            "operation": "Fill missing values",
            "column": column,
            "method": "median",
            "value_used": median_value,
            "rows_affected": missing_count
        })

    def classify_rows(self, issues, outliers=None):

        row_severity = {}

        # Add normal validation issues
        for issue in issues:

            row = issue["row"]
            severity = issue["severity"]

            if row not in row_severity:
                row_severity[row] = set()

            row_severity[row].add(severity)

        # Add statistical outliers as MEDIUM issues
        if outliers:

            for outlier in outliers:

                row = outlier["row"]

                if row not in row_severity:
                    row_severity[row] = set()

                row_severity[row].add("MEDIUM")

        rejected_indices = set()
        review_indices = set()

        # Decide what happens to each row
        for row, severities in row_severity.items():

            # HIGH/CRITICAL always wins
            if "HIGH" in severities or "CRITICAL" in severities:
                rejected_indices.add(row)

            # MEDIUM-only issues go to review
            elif "MEDIUM" in severities:
                review_indices.add(row)

        # Create rejected dataframe
        rejected_df = self.df.loc[
            self.df.index.isin(rejected_indices)
        ].copy()

        # Create review dataframe
        review_df = self.df.loc[
            self.df.index.isin(review_indices)
        ].copy()

        # Remove rejected and review rows from cleaned data
        rows_to_remove = rejected_indices.union(review_indices)

        self.df = self.df.loc[
            ~self.df.index.isin(rows_to_remove)
        ].copy()

        self.logs.append({
            "operation": "Classify rows",
            "rejected_rows": len(rejected_df),
            "review_rows": len(review_df)
        })

        return rejected_df, review_df
    def separate_review_rows(self, issues):
        review_indices = set()

        for issue in issues:
            if issue["severity"] == "MEDIUM":
                review_indices.add(issue["row"])

        review_df = self.df.loc[
            self.df.index.isin(review_indices)
        ].copy()

        self.df = self.df.loc[
            ~self.df.index.isin(review_indices)
        ].copy()

        self.logs.append({
             "operation": "Separate review rows",
             "rows_affected": len(review_df)
        })

        return review_df


    def get_data(self):
        return self.df

    def get_logs(self):
        return self.logs