import pandas as pd
import numpy as np

def load_dataset(file_path: str) -> pd.DataFrame:
    """Loads a CSV dataset."""
    try:
        return pd.read_csv(file_path)
    except Exception as e:
        raise ValueError(f"Error loading dataset: {e}")

def inspect_dataset(df: pd.DataFrame) -> dict:
    """Returns basic shape and column info."""
    return {
        "rows": df.shape[0],
        "columns": df.shape[1],
        "column_names": df.columns.tolist()
    }

def identify_feature_types(df: pd.DataFrame) -> dict:
    """Identifies numerical and categorical columns."""
    numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category', 'bool']).columns.tolist()

    return {
        "numerical": numerical_cols,
        "categorical": categorical_cols
    }

def detect_missing_values(df: pd.DataFrame) -> dict:
    """Returns missing value counts for each column."""
    missing = df.isnull().sum()
    missing_dict = missing[missing > 0].to_dict()
    return {
        "total_missing": int(missing.sum()),
        "missing_by_column": missing_dict
    }

def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Removes duplicate rows and returns the cleaned dataframe."""
    return df.drop_duplicates()

def get_descriptive_statistics(df: pd.DataFrame) -> dict:
    """Generates basic descriptive statistics for numerical columns."""
    desc = df.describe().to_dict()
    return desc
