import os
from data.loader import load_dataset, inspect_dataset, identify_feature_types, detect_missing_values, remove_duplicates, get_descriptive_statistics
from preprocessing.preprocessor import preprocess_data

def main():
    print("--- ML DATA PIPELINE TEST ---")
    file_path = "example_dataset.csv"
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return

    # 1. Load dataset
    print("\n1. Loading dataset...")
    df = load_dataset(file_path)
    print("Dataset loaded successfully.")

    # 2. Inspect dataset
    print("\n2. Inspecting dataset...")
    info = inspect_dataset(df)
    print(f"Shape: {info['rows']} rows, {info['columns']} columns")
    print(f"Columns: {info['column_names']}")

    # 3. Identify feature types
    print("\n3. Identifying feature types...")
    types = identify_feature_types(df)
    print(f"Numerical: {types['numerical']}")
    print(f"Categorical/Boolean: {types['categorical']}")

    # 4. Detect missing values
    print("\n4. Detecting missing values...")
    missing = detect_missing_values(df)
    print(f"Total missing: {missing['total_missing']}")
    print(f"Missing by column: {missing['missing_by_column']}")

    # 5. Remove duplicates
    print("\n5. Removing duplicates...")
    df_no_dup = remove_duplicates(df)
    print(f"Rows before: {info['rows']}, Rows after: {df_no_dup.shape[0]}")

    # 6. Descriptive statistics
    print("\n6. Descriptive statistics (first numerical column 'age')...")
    stats = get_descriptive_statistics(df_no_dup)
    if 'age' in stats:
        print(f"Age stats - Mean: {stats['age']['mean']:.2f}, Min: {stats['age']['min']}, Max: {stats['age']['max']}")

    # 7. Full preprocessing pipeline
    print("\n7. Running full preprocessing pipeline with target='target'...")
    result = preprocess_data(df_no_dup, target_column='target')

    X = result['X']
    y = result['y']

    print("\nProcessed Features (X) shape:", X.shape)
    print("Processed Features (X) head:")
    print(X.head())

    print("\nProcessed Target (y) shape:", y.shape)
    print("Processed Target (y) head:")
    print(y.head())

    print("\nPipeline test complete.")

if __name__ == "__main__":
    main()
