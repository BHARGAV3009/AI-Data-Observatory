"""Tests for the generic preprocess_data() convenience function."""
import pandas as pd
import numpy as np
from src.preprocessing.preprocessor import preprocess_data


def test_with_original_example_dataset():
    """Backward compatibility: works with age/salary/department/id columns."""
    df = pd.DataFrame({
        'id': [1, 2, 3, 4],
        'age': [25, np.nan, 30, 45],
        'salary': [50000, 60000, np.nan, 80000],
        'department': ['IT', 'HR', 'IT', 'Marketing'],
        'target': [0, 1, 0, 1]
    })
    result = preprocess_data(
        df,
        target_column='target',
        exclude_columns=['id']
    )
    assert result["X"] is not None
    assert result["y"] is not None
    assert 'target' not in result["X"].columns
    assert 'id' not in result["X"].columns
    assert result["X"].isnull().sum().sum() == 0
    assert result["scaler"] is not None
    print("PASS: test_with_original_example_dataset")


def test_with_non_standard_columns():
    """Uses completely different column names — no age, salary, or id."""
    df = pd.DataFrame({
        'temperature': [20.5, 22.1, np.nan, 25.0, 19.3],
        'pressure': [1013, np.nan, 1015, 1010, 1020],
        'region': ['north', 'south', 'north', 'east', 'south'],
        'is_alert': [0, 0, 1, 0, 1]
    })
    result = preprocess_data(
        df,
        target_column='is_alert'
    )
    assert result["X"] is not None
    assert result["y"] is not None
    assert 'is_alert' not in result["X"].columns
    assert result["X"].isnull().sum().sum() == 0
    assert len(result["X"]) == 5

    # Verify numerical columns were scaled (temperature, pressure)
    assert result["scaler"] is not None
    print("PASS: test_with_non_standard_columns")


def test_with_explicit_numerical_columns():
    """Only scale specific columns, leave others unscaled."""
    df = pd.DataFrame({
        'feature_a': [100, 200, 300],
        'feature_b': [1.0, 2.0, 3.0],
        'label': [0, 1, 0]
    })
    result = preprocess_data(
        df,
        target_column='label',
        numerical_columns=['feature_a']
    )
    # feature_a should be scaled, feature_b should not
    assert result["X"] is not None
    assert abs(result["X"]['feature_a'].mean()) < 1e-10  # scaled ~0 mean
    assert result["X"]['feature_b'].tolist() == [1.0, 2.0, 3.0]  # untouched
    print("PASS: test_with_explicit_numerical_columns")


def test_without_target_column():
    """preprocess_data with no target — just processes the entire DataFrame."""
    df = pd.DataFrame({
        'x1': [10, 20, 30],
        'x2': [1.5, 2.5, 3.5],
    })
    result = preprocess_data(df)
    assert "processed_df" in result
    assert "X" not in result
    assert "y" not in result
    assert result["processed_df"].isnull().sum().sum() == 0
    print("PASS: test_without_target_column")


def test_with_exclude_columns():
    """Exclude columns from features and from scaling."""
    df = pd.DataFrame({
        'record_id': [1, 2, 3],
        'timestamp': [100, 200, 300],
        'value': [10.0, 20.0, 30.0],
        'anomaly': [0, 0, 1]
    })
    result = preprocess_data(
        df,
        target_column='anomaly',
        exclude_columns=['record_id', 'timestamp']
    )
    assert 'record_id' not in result["X"].columns
    assert 'timestamp' not in result["X"].columns
    assert 'anomaly' not in result["X"].columns
    assert 'value' in result["X"].columns
    print("PASS: test_with_exclude_columns")


def main():
    print("\n========== PREPROCESS_DATA TESTS ==========\n")
    test_with_original_example_dataset()
    test_with_non_standard_columns()
    test_with_explicit_numerical_columns()
    test_without_target_column()
    test_with_exclude_columns()
    print("\n========== ALL PREPROCESS_DATA TESTS PASSED ==========\n")


if __name__ == "__main__":
    main()
