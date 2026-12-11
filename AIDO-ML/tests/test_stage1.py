import os
import pandas as pd
import numpy as np

from src.data.loader import (
    load_dataset,
    inspect_dataset,
    identify_feature_types,
    detect_missing_values,
    remove_duplicates,
    get_descriptive_statistics
)

from src.preprocessing.preprocessor import (
    separate_features_target,
    split_dataset,
    create_imputer,
    fit_imputer,
    transform_imputer,
    fit_preprocessors,
    transform_preprocessors,
    fit_encoder,
    transform_encoder,
    scale_numerical_features,
    preprocess_train_test
)


def main():

    print("\n========== ML DATA PIPELINE TEST ==========")

    # --------------------------------------------------
    # 1. LOAD DATASET
    # --------------------------------------------------

    print("\n1. Loading dataset...")

    file_path = "data/example_dataset.csv"

    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return

    df = load_dataset(file_path)

    print("Dataset loaded successfully.")
    print(df.head())

    # --------------------------------------------------
    # 2. INSPECT DATASET
    # --------------------------------------------------

    print("\n2. Inspecting dataset...")

    info = inspect_dataset(df)

    print("Shape:", info['rows'], "rows,", info['columns'], "columns")
    print("Columns:", info['column_names'])

    # --------------------------------------------------
    # 3. IDENTIFY FEATURE TYPES
    # --------------------------------------------------

    print("\n3. Identifying feature types...")

    types = identify_feature_types(df)

    print("Numerical:", types['numerical'])
    print("Categorical:", types['categorical'])

    # --------------------------------------------------
    # 4. DETECT MISSING VALUES
    # --------------------------------------------------

    print("\n4. Detecting missing values...")

    missing = detect_missing_values(df)

    print("Total missing:", missing['total_missing'])
    print("Missing by column:", missing['missing_by_column'])

    # --------------------------------------------------
    # 5. REMOVE DUPLICATES
    # --------------------------------------------------

    print("\n5. Removing duplicates...")

    df_no_dup = remove_duplicates(df)

    print("Rows before:", len(df))
    print("Rows after:", len(df_no_dup))

    # --------------------------------------------------
    # 6. DESCRIPTIVE STATISTICS
    # --------------------------------------------------

    print("\n6. Descriptive statistics...")

    stats = get_descriptive_statistics(df_no_dup)

    if 'age' in stats:
        print("Age statistics:")
        print("Mean:", stats['age']['mean'])
        print("Minimum:", stats['age']['min'])
        print("Maximum:", stats['age']['max'])

    # --------------------------------------------------
    # 7. SEPARATE FEATURES AND TARGET
    # --------------------------------------------------

    print("\n7. Separating features and target...")

    X, y = separate_features_target(
        df_no_dup,
        target_column='target',
        exclude_columns=['id']
    )

    print("Features shape:", X.shape)
    print("Target shape:", y.shape)

    assert 'target' not in X.columns
    assert 'id' not in X.columns

    print("Feature and target separation passed.")

    # --------------------------------------------------
    # 8. TRAIN-TEST SPLIT
    # --------------------------------------------------

    print("\n8. Testing train-test split...")

    X_train, X_test, y_train, y_test = split_dataset(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))

    print("Training target:", len(y_train))
    print("Testing target:", len(y_test))

    assert len(X_train) + len(X_test) == len(X)
    assert len(y_train) == len(X_train)
    assert len(y_test) == len(X_test)

    # Check reproducibility
    X_train2, X_test2, y_train2, y_test2 = split_dataset(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    assert X_test.equals(X_test2)

    print("Train-test split test passed.")

    # --------------------------------------------------
    # 9. TEST SIMPLE IMPUTER
    # --------------------------------------------------

    print("\n9. Testing SimpleImputer...")

    imputer = create_imputer(strategy='mean')

    print("Imputer strategy:", imputer.strategy)

    assert imputer.strategy == 'mean'

    print("SimpleImputer creation passed.")

    # --------------------------------------------------
    # 10. TEST FIT IMPUTER
    # --------------------------------------------------

    print("\n10. Testing fit_imputer...")

    train_data = pd.DataFrame({
        'age': [20, 30, np.nan, 40],
        'salary': [30000, 40000, np.nan, 50000]
    })

    imputer = fit_imputer(
        df=train_data,
        columns=['age', 'salary'],
        strategy='mean'
    )

    print("Learned statistics:", imputer.statistics_)

    assert list(imputer.statistics_) == [30.0, 40000.0]

    print("fit_imputer test passed.")

    # --------------------------------------------------
    # 11. TEST TRANSFORM IMPUTER
    # --------------------------------------------------

    print("\n11. Testing transform_imputer...")

    test_data = pd.DataFrame({
        'age': [25, np.nan],
        'salary': [60000, np.nan]
    })

    test_transformed = transform_imputer(
        test_data,
        ['age', 'salary'],
        imputer
    )

    print(test_transformed)

    assert test_transformed.loc[1, 'age'] == 30
    assert test_transformed.loc[1, 'salary'] == 40000

    print("transform_imputer test passed.")

    # --------------------------------------------------
    # 12. TEST CATEGORICAL IMPUTATION
    # --------------------------------------------------

    print("\n12. Testing categorical imputation...")

    train_data = pd.DataFrame({
        'department': ['HR', 'IT', np.nan, 'HR', 'IT', 'HR']
    })

    test_data = pd.DataFrame({
        'department': ['Finance', np.nan]
    })

    categorical_imputer = fit_imputer(
        df=train_data,
        columns=['department'],
        strategy='most_frequent'
    )

    train_transformed = transform_imputer(
        train_data,
        ['department'],
        categorical_imputer
    )

    test_transformed = transform_imputer(
        test_data,
        ['department'],
        categorical_imputer
    )

    print("Learned category:", categorical_imputer.statistics_[0])
    print(test_transformed)

    assert categorical_imputer.statistics_[0] == 'HR'
    assert test_transformed.loc[1, 'department'] == 'HR'

    print("Categorical imputation test passed.")

    # --------------------------------------------------
    # 13. TEST FIT PREPROCESSORS
    # --------------------------------------------------

    print("\n13. Testing fit_preprocessors...")

    X_train_sample = pd.DataFrame({
        'age': [20, 30, np.nan, 40],
        'salary': [30000, 40000, np.nan, 50000],
        'department': ['HR', 'IT', 'HR', np.nan]
    })

    numerical_columns = ['age', 'salary']
    categorical_columns = ['department']

    numerical_imputer, categorical_imputer = fit_preprocessors(
        X_train_sample,
        numerical_columns,
        categorical_columns
    )

    print("Numerical statistics:", numerical_imputer.statistics_)
    print("Categorical statistics:", categorical_imputer.statistics_)

    assert list(numerical_imputer.statistics_) == [30.0, 40000.0]
    assert list(categorical_imputer.statistics_) == ['HR']

    print("fit_preprocessors test passed.")

    # --------------------------------------------------
    # 14. TEST TRANSFORM PREPROCESSORS
    # --------------------------------------------------

    print("\n14. Testing transform_preprocessors...")

    X_test_sample = pd.DataFrame({
        'age': [25, np.nan],
        'salary': [60000, np.nan],
        'department': ['Finance', np.nan]
    })

    X_train_transformed = transform_preprocessors(
        X_train_sample,
        numerical_columns,
        categorical_columns,
        numerical_imputer,
        categorical_imputer
    )

    X_test_transformed = transform_preprocessors(
        X_test_sample,
        numerical_columns,
        categorical_columns,
        numerical_imputer,
        categorical_imputer
    )

    print("Training data:")
    print(X_train_transformed)

    print("Testing data:")
    print(X_test_transformed)

    assert X_train_transformed.isnull().sum().sum() == 0
    assert X_test_transformed.isnull().sum().sum() == 0

    assert X_test_transformed.loc[1, 'age'] == 30
    assert X_test_transformed.loc[1, 'salary'] == 40000
    assert X_test_transformed.loc[1, 'department'] == 'HR'

    print("transform_preprocessors test passed.")

    # --------------------------------------------------
    # 15. TEST FIT ENCODER
    # --------------------------------------------------

    print("\n15. Testing fit_encoder...")

    # Fit encoder using imputed training data
    encoder = fit_encoder(
        X_train_transformed,
        categorical_columns
    )

    print("Learned categories:", encoder.categories_)

    assert list(encoder.categories_[0]) == ['HR', 'IT']

    print("fit_encoder test passed.")
    # --------------------------------------------------
    # 16. TEST TRANSFORM ENCODER
    # --------------------------------------------------

    print("\n16. Testing transform_encoder...")

    X_train_encoded = transform_encoder(
        X_train_transformed,
        categorical_columns,
        encoder
    )

    X_test_encoded = transform_encoder(
        X_test_transformed,
        categorical_columns,
        encoder
    )

    print("Encoded training data:")
    print(X_train_encoded)

    print("Encoded testing data:")
    print(X_test_encoded)

    assert 'department' not in X_train_encoded.columns
    assert list(X_train_encoded.columns) == list(X_test_encoded.columns)

    print("transform_encoder test passed.")

    # --------------------------------------------------
    # 17. TEST SCALER
    # --------------------------------------------------

    print("\n17. Testing scaler...")

    scaler_train = pd.DataFrame({
        'age': [20, 30, 40],
        'salary': [30000, 40000, 50000]
    })

    scaler_test = pd.DataFrame({
        'age': [40],
        'salary': [50000]
    })

    train_scaled, scaler = scale_numerical_features(
        scaler_train,
        columns=['age', 'salary']
    )

    test_scaled, _ = scale_numerical_features(
        scaler_test,
        columns=['age', 'salary'],
        scaler=scaler
    )

    print("Scaled training data:")
    print(train_scaled)

    print("Scaled testing data:")
    print(test_scaled)

    assert round(test_scaled.iloc[0]['age'], 5) == 1.22474
    assert round(test_scaled.iloc[0]['salary'], 5) == 1.22474

    print("Scaler test passed.")

    # --------------------------------------------------
    # 18. COMPLETE TRAIN-TEST PREPROCESSING PIPELINE
    # --------------------------------------------------

    print("\n18. Testing complete preprocessing pipeline...")

    sample_data = pd.DataFrame({
        'age': [20, 30, np.nan, 40, 25, 35, 45, 50, 28, 32],
        'salary': [30000, 40000, np.nan, 50000, 35000,
                   45000, 60000, 55000, 32000, 42000],
        'department': ['HR', 'IT', 'HR', np.nan, 'Finance',
                       'IT', 'HR', 'Finance', 'IT', 'HR'],
        'target': [0, 1, 0, 1, 0, 1, 0, 1, 0, 1]
    })

    # Separate features and target
    X, y = separate_features_target(
        sample_data,
        target_column='target'
    )

    # Split before preprocessing
    X_train, X_test, y_train, y_test = split_dataset(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    numerical_columns = ['age', 'salary']
    categorical_columns = ['department']

    # Run complete preprocessing
    X_train_processed, X_test_processed, preprocessors = preprocess_train_test(
        X_train,
        X_test,
        numerical_columns,
        categorical_columns
    )

    print("\nProcessed training data:")
    print(X_train_processed)

    print("\nProcessed testing data:")
    print(X_test_processed)

    # Verify missing values
    assert X_train_processed.isnull().sum().sum() == 0
    assert X_test_processed.isnull().sum().sum() == 0

    # Verify feature columns and order
    assert list(X_train_processed.columns) == list(X_test_processed.columns)

    # Verify row counts
    assert len(X_train_processed) == len(X_train)
    assert len(X_test_processed) == len(X_test)

    # Verify preprocessing objects
    assert preprocessors['numerical_imputer'] is not None
    assert preprocessors['categorical_imputer'] is not None
    assert preprocessors['encoder'] is not None
    assert preprocessors['scaler'] is not None

    print("\nAll preprocessing objects returned successfully.")

    print("\nComplete preprocessing pipeline test passed.")

    # --------------------------------------------------
    # FINAL RESULT
    # --------------------------------------------------

    print("\n========================================")
    print("ALL ML PIPELINE TESTS COMPLETED!")
    print("========================================")


if __name__ == "__main__":
    main()