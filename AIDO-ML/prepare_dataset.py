import pandas as pd
from src.evaluation.splitting import (
    make_feature_groups,
    partition_summary,
    split_grouped_train_validation_test,
)


# ==========================================
# 1. LOAD DATASET
# ==========================================

df = pd.read_csv("data/creditcard.csv")

print("Dataset loaded successfully!")
print("Original Dataset Shape:", df.shape)


# ==========================================
# 2. SEPARATE FEATURES AND TARGET
# ==========================================

X = df.drop(columns=["Class", "Time"])
y = df["Class"]

print("\nFeature Shape:", X.shape)
print("Target Shape:", y.shape)


# ==========================================
# 3. CREATE GROUPS
# ==========================================

groups = make_feature_groups(X)

print("\nTotal Unique Groups:", len(set(groups)))


# ==========================================
# 4. SPLIT DATASET
# ==========================================

partitions = split_grouped_train_validation_test(X, y, groups)
train_indices = partitions["train"]
validation_indices = partitions["validation"]
test_indices = partitions["test"]


# ==========================================
# 5. CREATE TRAINING AND TESTING DATA
# ==========================================

X_train = X.iloc[train_indices]
X_validation = X.iloc[validation_indices]
X_test = X.iloc[test_indices]

y_train = y.iloc[train_indices]
y_validation = y.iloc[validation_indices]
y_test = y.iloc[test_indices]


# ==========================================
# 6. DISPLAY RESULTS
# ==========================================

print("\nTraining Feature Shape:", X_train.shape)
print("Validation Feature Shape:", X_validation.shape)
print("Testing Feature Shape:", X_test.shape)

print("\nTraining Target Distribution:")
print(y_train.value_counts())

print("\nValidation Target Distribution:")
print(y_validation.value_counts())

print("\nTesting Target Distribution:")
print(y_test.value_counts())

print("\nPartition Summary:")
print(partition_summary(y, partitions))


# ==========================================
# 7. CHECK GROUP LEAKAGE
# ==========================================

train_groups = set(groups[train_indices])
test_groups = set(groups[test_indices])
validation_groups = set(groups[validation_indices])

print("\nTrain/test overlapping groups:", len(train_groups.intersection(test_groups)))
print("Train/validation overlapping groups:", len(train_groups.intersection(validation_groups)))
print("Validation/test overlapping groups:", len(validation_groups.intersection(test_groups)))

print("\nGroup-aware train/validation/test splitting completed!")
