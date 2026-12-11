import pandas as pd

df = pd.read_csv("data/creditcard.csv")

print("First five records:")
print(df.head())

print("\nDataset shape:")
print(df.shape)

print("\nDataset information:")
df.info()

print("\nMissing Values:")
print(df.isnull().sum().sum())

print("\nDuplicate Records:")
print(df.duplicated().sum())

print("\nTransaction Distribution:")
print(df["Class"].value_counts())

print("\nTransaction Distribution Percentage:")
print(df["Class"].value_counts(normalize=True) * 100)

duplicates = df[df.duplicated(keep=False)]

print("\nDuplicate Records:")
print(duplicates.shape)

print("\nDuplicate Class Distribution:")
print(duplicates["Class"].value_counts())

print("\nSample Duplicate Records:")
print(duplicates.head(10))

duplicate_rows = df[df.duplicated()]

print("\nDuplicate occurrences by class:")
print(duplicate_rows["Class"].value_counts())

print("\nUnique duplicate patterns:")
print(df[df.duplicated(keep=False)].groupby(
    list(df.columns)
).size().value_counts().sort_index())