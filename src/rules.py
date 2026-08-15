import pandas as pd
import re

class Rule:
    def validate(self, df):
        raise NotImplementedError


class RequiredRule(Rule):

    def __init__(self, column):
        self.column = column

    def validate(self, df):
        issues = []

        if self.column not in df.columns:
            return issues

        for index, value in df[self.column].items():

            if pd.isna(value):
                issues.append({
                    "row": index,
                    "column": self.column,
                    "issue": "Missing required value",
                    "value": None,
                    "severity": "LOW"
                })

        return issues


class RangeRule(Rule):

    def __init__(self, column, minimum=None, maximum=None):
        self.column = column
        self.minimum = minimum
        self.maximum = maximum

    def validate(self, df):
        issues = []

        if self.column not in df.columns:
            return issues

        for index, value in df[self.column].items():

            if pd.isna(value):
                continue

            if self.minimum is not None and value < self.minimum:
                issues.append({
                    "row": index,
                    "column": self.column,
                    "issue": "Value below minimum",
                    "value": value,
                    "severity": "HIGH"
                })

            elif self.maximum is not None and value > self.maximum:
                issues.append({
                    "row": index,
                    "column": self.column,
                    "issue": "Value above maximum",
                    "value": value,
                    "severity": "HIGH"
                })

        return issues

class UniqueRule(Rule):

    def __init__(self, column):
        self.column = column

    def validate(self, df):
        issues = []

        if self.column not in df.columns:
            return issues

        duplicates = df[self.column].duplicated(keep=False)

        for index in df[duplicates].index:
            issues.append({
                "row": index,
                "column": self.column,
                "issue": "Duplicate value",
                "value": df.loc[index, self.column],
                "severity": "CRITICAL"
            })

        return issues

class RegexRule(Rule):

    def __init__(self, column, pattern, issue_message):
        self.column = column
        self.pattern = pattern
        self.issue_message = issue_message

    def validate(self, df):
        issues = []

        if self.column not in df.columns:
            return issues

        for index, value in df[self.column].items():

            if pd.isna(value):
                continue

            if not re.match(self.pattern, str(value)):
                issues.append({
                    "row": index,
                    "column": self.column,
                    "issue": self.issue_message,
                    "value": value,
                    "severity": "MEDIUM"
                })

        return issues

