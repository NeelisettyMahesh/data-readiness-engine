class DataValidator:

    def __init__(self, df, rules):
        self.df = df
        self.rules = rules

    def validate(self):
        all_issues = []

        for rule in self.rules:
            issues = rule.validate(self.df)
            all_issues.extend(issues)

        return all_issues