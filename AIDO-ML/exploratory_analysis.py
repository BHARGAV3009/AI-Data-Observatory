import pandas as pd
import matplotlib.pyplot as plt


# ==========================================
# 1. LOAD DATASET
# ==========================================

df = pd.read_csv("data/creditcard.csv")

print("Dataset loaded successfully!")
print("Dataset Shape:", df.shape)


# ==========================================
# 2. GENUINE VS FRAUD TRANSACTIONS
# ==========================================

class_counts = df["Class"].value_counts().sort_index()

plt.figure(figsize=(8, 5))

plt.bar(
    ["Genuine", "Fraud"],
    class_counts.values
)

plt.title("Genuine vs Fraudulent Transactions")
plt.xlabel("Transaction Type")
plt.ylabel("Number of Transactions")

plt.show()


# ==========================================
# 3. TRANSACTION AMOUNT DISTRIBUTION
# ==========================================

plt.figure(figsize=(8, 5))

plt.hist(
    df[df["Class"] == 0]["Amount"],
    bins=50,
    alpha=0.6,
    label="Genuine"
)

plt.hist(
    df[df["Class"] == 1]["Amount"],
    bins=50,
    alpha=0.6,
    label="Fraud"
)

plt.title("Transaction Amount Distribution")
plt.xlabel("Transaction Amount")
plt.ylabel("Frequency")
plt.legend()

plt.show()


# ==========================================
# 4. AVERAGE TRANSACTION AMOUNT
# ==========================================

print("\nAverage Transaction Amount:")

print(
    df.groupby("Class")["Amount"].mean()
)


# ==========================================
# 5. MEDIAN TRANSACTION AMOUNT
# ==========================================

print("\nMedian Transaction Amount:")

print(
    df.groupby("Class")["Amount"].median()
)


# ==========================================
# 6. TRANSACTION DISTRIBUTION BY HOUR
# ==========================================

# Convert elapsed seconds into an approximate hour (0-23)
df["Hour"] = (df["Time"] // 3600) % 24

# Group transactions by hour and class
hourly_transactions = df.groupby(
    ["Hour", "Class"]
).size().unstack(fill_value=0)

# Plot the results
hourly_transactions.plot(
    figsize=(10, 5),
    title="Genuine vs Fraudulent Transactions by Hour"
)

plt.xlabel("Hour")
plt.ylabel("Number of Transactions")
plt.legend(["Genuine", "Fraud"])

plt.show()


# ==========================================
# 7. PRINT HOURLY TRANSACTION COUNTS
# ==========================================

print("\nHourly Transaction Counts:")

print(hourly_transactions)


print("\nExploratory Data Analysis Completed!")

print("\nHourly Fraud Transactions:")
print(hourly_transactions[1])

print("\nHourly Genuine Transactions:")
print(hourly_transactions[0])

# Calculate total transactions per hour
hourly_total = hourly_transactions.sum(axis=1)

# Calculate fraud percentage per hour
hourly_fraud_percentage = (
    hourly_transactions[1] / hourly_total
) * 100

print("\nFraud Percentage by Hour:")
print(hourly_fraud_percentage.round(2))

# Identify the hour with the highest fraud percentage
highest_fraud_hour = hourly_fraud_percentage.idxmax()

print("\nHour with Highest Fraud Percentage:")
print(highest_fraud_hour)

print(
    "Fraud Percentage:",
    round(hourly_fraud_percentage.max(), 2),
    "%"
)