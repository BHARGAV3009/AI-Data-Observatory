import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
import numpy as np

def handle_missing_values(df: pd.DataFrame, strategy: str = 'mean') -> pd.DataFrame:
    """Fills missing values based on simple strategies (mean, median, mode, or drop)."""
    df_clean = df.copy()
    if strategy == 'drop':
        df_clean = df_clean.dropna()
    elif strategy == 'mean':
        num_cols = df_clean.select_dtypes(include=[np.number]).columns
        df_clean[num_cols] = df_clean[num_cols].fillna(df_clean[num_cols].mean())
        # For categorical, fill with mode
        cat_cols = df_clean.select_dtypes(exclude=[np.number]).columns
        for col in cat_cols:
            if df_clean[col].isnull().sum() > 0:
                df_clean[col] = df_clean[col].fillna(df_clean[col].mode()[0])
    elif strategy == 'median':
        num_cols = df_clean.select_dtypes(include=[np.number]).columns
        df_clean[num_cols] = df_clean[num_cols].fillna(df_clean[num_cols].median())
        cat_cols = df_clean.select_dtypes(exclude=[np.number]).columns
        for col in cat_cols:
            if df_clean[col].isnull().sum() > 0:
                df_clean[col] = df_clean[col].fillna(df_clean[col].mode()[0])
    return df_clean

def encode_categorical_variables(df: pd.DataFrame, columns: list = None) -> tuple[pd.DataFrame, dict]:
    """Encodes categorical variables using LabelEncoder."""
    df_encoded = df.copy()
    if columns is None:
        columns = df_encoded.select_dtypes(include=['object', 'category', 'bool']).columns.tolist()

    encoders = {}
    for col in columns:
        le = LabelEncoder()
        df_encoded[col] = le.fit_transform(df_encoded[col].astype(str))
        encoders[col] = le
    return df_encoded, encoders

def scale_numerical_features(df: pd.DataFrame, columns: list = None) -> tuple[pd.DataFrame, StandardScaler]:
    """Scales numerical features using StandardScaler."""
    df_scaled = df.copy()
    if columns is None:
        columns = df_scaled.select_dtypes(include=[np.number]).columns.tolist()

    scaler = StandardScaler()
    if len(columns) > 0:
        df_scaled[columns] = scaler.fit_transform(df_scaled[columns])
    return df_scaled, scaler

def separate_features_target(df: pd.DataFrame, target_column: str) -> tuple[pd.DataFrame, pd.Series]:
    """Separates the dataset into features (X) and target (y)."""
    if target_column not in df.columns:
        raise ValueError(f"Target column '{target_column}' not found in dataset.")

    X = df.drop(columns=[target_column])
    y = df[target_column]
    return X, y

def preprocess_data(df: pd.DataFrame, target_column: str = None) -> dict:
    """A convenience function that runs a standard preprocessing pipeline."""
    df_clean = handle_missing_values(df, strategy='mean')
    df_encoded, encoders = encode_categorical_variables(df_clean)

    # Do not scale the target column
    scale_cols = df_encoded.select_dtypes(include=[np.number]).columns.tolist()
    if target_column and target_column in scale_cols:
        scale_cols.remove(target_column)

    df_scaled, scaler = scale_numerical_features(df_encoded, columns=scale_cols)

    result = {
        "processed_df": df_scaled,
        "encoders": encoders,
        "scaler": scaler
    }

    if target_column:
        X, y = separate_features_target(df_scaled, target_column)
        result["X"] = X
        result["y"] = y

    return result
