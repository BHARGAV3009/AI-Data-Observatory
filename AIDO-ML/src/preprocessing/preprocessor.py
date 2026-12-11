import pandas as pd
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
import numpy as np

def handle_missing_values(df: pd.DataFrame, strategy: str = 'mean') -> pd.DataFrame:
    """Fills missing numerical values using mean, median, or drop.
    Categorical missing values are filled using mode.
    """

    if strategy not in ['drop', 'mean', 'median']:
        raise ValueError("Invalid strategy. Choose 'drop', 'mean', or 'median'.")

    df_clean = df.copy()

    if strategy == 'drop':
        df_clean = df_clean.dropna()
        return df_clean

    # Identify numerical and categorical columns
    num_cols = df_clean.select_dtypes(include=[np.number]).columns
    cat_cols = df_clean.select_dtypes(exclude=[np.number]).columns

    # Fill numerical missing values
    if strategy == 'mean':
        df_clean[num_cols] = df_clean[num_cols].fillna(
            df_clean[num_cols].mean()
        )

    elif strategy == 'median':
        df_clean[num_cols] = df_clean[num_cols].fillna(
            df_clean[num_cols].median()
        )

    # Fill categorical missing values using mode
    for col in cat_cols:
        if df_clean[col].isnull().sum() > 0:
            mode_values = df_clean[col].mode()

            if not mode_values.empty:
                df_clean[col] = df_clean[col].astype('object')
                df_clean[col] = df_clean[col].fillna(mode_values.iloc[0])

    return df_clean

def encode_categorical_variables(
    df: pd.DataFrame,
    columns: list = None,
    encoder: OneHotEncoder = None
) -> tuple[pd.DataFrame, OneHotEncoder]:

    df_encoded = df.copy()

    if columns is None:
        columns = df_encoded.select_dtypes(
            include=['object', 'category', 'bool']
        ).columns.tolist()

    if not columns:
        return df_encoded, encoder

    if encoder is None:
        encoder = OneHotEncoder(
            handle_unknown='ignore',
            sparse_output=False
        )
        encoded_array = encoder.fit_transform(df_encoded[columns])
    else:
        encoded_array = encoder.transform(df_encoded[columns])

    encoded_columns = encoder.get_feature_names_out(columns)

    encoded_df = pd.DataFrame(
        encoded_array,
        columns=encoded_columns,
        index=df_encoded.index
    )

    df_encoded = df_encoded.drop(columns=columns)
    df_encoded = pd.concat([df_encoded, encoded_df], axis=1)

    return df_encoded, encoder

def scale_numerical_features(df: pd.DataFrame, columns: list = None, scaler: StandardScaler = None) -> tuple[pd.DataFrame, StandardScaler]:
    """Scales numerical features using StandardScaler."""
    df_scaled = df.copy()

    if columns is None:
        columns = df_scaled.select_dtypes(include=[np.number]).columns.tolist()

    if len(columns) > 0:
        if scaler is None:
            scaler = StandardScaler()
            df_scaled[columns] = scaler.fit_transform(df_scaled[columns])
        else:
            df_scaled[columns] = scaler.transform(df_scaled[columns])
    return df_scaled, scaler

def separate_features_target(df: pd.DataFrame, target_column: str, exclude_columns: list = None) -> tuple[pd.DataFrame, pd.Series]:
    """Separates the dataset into features (X) and target (y)."""

    if target_column not in df.columns:
        raise ValueError(f"Target column '{target_column}' not found in dataset.")

    if exclude_columns is None:
        exclude_columns = []

    columns_to_drop = [target_column] + exclude_columns

    X = df.drop(columns=columns_to_drop, errors='ignore')
    y = df[target_column]

    return X, y

def preprocess_data(
    df: pd.DataFrame,
    target_column: str = None,
    numerical_columns: list = None,
    exclude_columns: list = None
) -> dict:
    """A convenience function that runs a standard preprocessing pipeline.

    Steps: handle missing values → encode categoricals → scale numericals.

    Args:
        df: Input DataFrame.
        target_column: Name of the target/label column (excluded from features).
        numerical_columns: Columns to scale.  If None, all numerical columns
            (except target_column and exclude_columns) are scaled.
        exclude_columns: Columns to drop from features (e.g. ['id', 'Time']).
    """
    df_clean = handle_missing_values(df, strategy='mean')
    df_encoded, encoders = encode_categorical_variables(df_clean)

    if exclude_columns is None:
        exclude_columns = []

    # Determine which columns to scale
    if numerical_columns is None:
        skip = set(exclude_columns)
        if target_column:
            skip.add(target_column)
        numerical_columns = [
            col for col in df_encoded.select_dtypes(include=[np.number]).columns
            if col not in skip
        ]

    df_scaled, scaler = scale_numerical_features(
        df_encoded, columns=numerical_columns
    )

    result = {
        "processed_df": df_scaled,
        "encoders": encoders,
        "scaler": scaler
    }

    if target_column:
        X, y = separate_features_target(
            df_scaled, target_column, exclude_columns=exclude_columns
        )
        result["X"] = X
        result["y"] = y

    return result

def split_dataset(X: pd.DataFrame, y: pd.Series, test_size: float = 0.2, random_state: int = 42) -> tuple:

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size = test_size, random_state=random_state)

    return X_train, X_test, y_train, y_test

def create_imputer(strategy="mean"):
    imputer = SimpleImputer(strategy=strategy)
    return imputer

def fit_imputer(df: pd.DataFrame, columns: list, strategy: str= 'mean'):
    imputer = create_imputer(strategy)
    imputer.fit(df[columns])
    return imputer

def transform_imputer(df: pd.DataFrame, columns: list, imputer: SimpleImputer) -> pd.DataFrame:

    df_transformed = df.copy()

    df_transformed[columns] = imputer.transform(df_transformed[columns])

    return df_transformed

def fit_preprocessors(
    X_train: pd.DataFrame,
    numerical_columns: list,
    categorical_columns: list
):
    numerical_imputer = None
    categorical_imputer = None

    if numerical_columns:
        numerical_imputer = fit_imputer(
            X_train,
            numerical_columns,
            strategy='mean'
        )

    if categorical_columns:
        categorical_imputer = fit_imputer(
            X_train,
            categorical_columns,
            strategy='most_frequent'
        )

    return numerical_imputer, categorical_imputer

def transform_preprocessors(
    df: pd.DataFrame,
    numerical_columns: list,
    categorical_columns: list,
    numerical_imputer,
    categorical_imputer
):
    df_transformed = df.copy()

    if numerical_imputer is not None:
        df_transformed = transform_imputer(
            df_transformed,
            numerical_columns,
            numerical_imputer
        )

    if categorical_imputer is not None:
        df_transformed = transform_imputer(
            df_transformed,
            categorical_columns,
            categorical_imputer
        )

    return df_transformed

def fit_encoder(
    X_train: pd.DataFrame,
    categorical_columns: list
):
    _, encoder = encode_categorical_variables(
        X_train,
        columns=categorical_columns
    )

    return encoder

def transform_encoder(
    df: pd.DataFrame,
    categorical_columns: list,
    encoder
):
    df_transformed = df.drop(columns=categorical_columns).copy()

    encoded_array = encoder.transform(
        df[categorical_columns]
    )

    encoded_columns = encoder.get_feature_names_out(
        categorical_columns
    )

    encoded_df = pd.DataFrame(
        encoded_array,
        columns=encoded_columns,
        index=df.index
    )

    df_transformed = pd.concat(
        [df_transformed, encoded_df],
        axis=1
    )

    return df_transformed

def preprocess_train_test(
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    numerical_columns: list,
    categorical_columns: list
):
    """
    Complete preprocessing pipeline.

    Fits preprocessing objects using training data only,
    then transforms both training and testing data.
    """

    # Step 1: Fit imputers using training data
    numerical_imputer, categorical_imputer = fit_preprocessors(
        X_train,
        numerical_columns,
        categorical_columns
    )

    # Step 2: Transform missing values
    X_train_processed = transform_preprocessors(
        X_train,
        numerical_columns,
        categorical_columns,
        numerical_imputer,
        categorical_imputer
    )

    X_test_processed = transform_preprocessors(
        X_test,
        numerical_columns,
        categorical_columns,
        numerical_imputer,
        categorical_imputer
    )

    # Step 3: Fit encoder using training data only
    encoder = None

    if categorical_columns:
        encoder = fit_encoder(
            X_train_processed,
            categorical_columns
        )

        # Step 4: Transform categorical features
        X_train_processed = transform_encoder(
            X_train_processed,
            categorical_columns,
            encoder
        )

        X_test_processed = transform_encoder(
            X_test_processed,
            categorical_columns,
            encoder
        )

    # Step 5: Fit scaler using training data only
    scaler = None

    if numerical_columns:
        X_train_processed, scaler = scale_numerical_features(
            X_train_processed,
            columns=numerical_columns
        )

        # Step 6: Transform testing data using the same scaler
        X_test_processed, _ = scale_numerical_features(
            X_test_processed,
            columns=numerical_columns,
            scaler=scaler
        )

    # Step 7: Store fitted preprocessing objects
    preprocessors = {
        'numerical_imputer': numerical_imputer,
        'categorical_imputer': categorical_imputer,
        'encoder': encoder,
        'scaler': scaler,
        'numerical_columns': numerical_columns,
        'categorical_columns': categorical_columns
    }

    return X_train_processed, X_test_processed, preprocessors
