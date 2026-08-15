import pandas as pd
from sklearn.ensemble import IsolationForest


class OutlierDetector:

    def __init__(self, df):
        self.df = df
        self.outliers = []

    def detect(self, columns=None):

        if columns is None:
            columns = self.df.select_dtypes(
                include="number"
            ).columns.tolist()

        # Remove ID columns because IDs are not meaningful
        # for statistical outlier detection.
        columns = [
            column
            for column in columns
            if column != "customer_id"
        ]

        if not columns:
            return self.outliers

        data = self.df[columns].copy()

        # Isolation Forest cannot work with missing values,
        # so temporarily fill missing values with median.
        data = data.fillna(data.median())

        model = IsolationForest(
            contamination="auto",
            random_state=42
        )

        predictions = model.fit_predict(data)

        for index, prediction in zip(
            data.index,
            predictions
        ):

            if prediction == -1:

                # Store the actual values for this row
                values = {}

                for column in columns:
                    values[column] = self.df.loc[
                        index,
                        column
                    ]

                self.outliers.append({
                    "row": index,
                    "columns": columns,
                    "values": values,
                    "issue": "Statistical outlier",
                    "severity": "MEDIUM"
                })

        return self.outliers