import pandas as pd


def profile_dataset(file_path):
    df = pd.read_csv(file_path)

    print("===== DATASET PROFILE =====")

    # Basic information
    rows, columns = df.shape

    print(f"Rows: {rows}")
    print(f"Columns: {columns}")

    # Column data types
    print("\n===== COLUMN DATA TYPES =====")
    print(df.dtypes)

    # Missing values
    print("\n===== MISSING VALUES =====")
    print(df.isnull().sum())

    # Duplicate rows
    print("\n===== DUPLICATES =====")
    duplicate_rows = df.duplicated().sum()
    print(f"Duplicate rows: {duplicate_rows}")

    # Unique values
    print("\n===== UNIQUE VALUES =====")
    print(df.nunique())

    # Numerical columns
    numerical_columns = df.select_dtypes(include="number").columns

    print("\n===== NUMERICAL COLUMNS =====")
    print(list(numerical_columns))

    # Categorical/string columns
    categorical_columns = df.select_dtypes(include=["str", "object", "category"]).columns

    print("\n===== CATEGORICAL COLUMNS =====")
    print(list(categorical_columns))

    # Basic statistics
    print("\n===== NUMERICAL STATISTICS =====")
    print(df[numerical_columns].describe())

    return df