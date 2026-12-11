import pandas as pd
import numpy as np

# Create a small dataset with numerical, categorical, missing values, and duplicates
data = {
    'id': [1, 2, 3, 4, 5, 5, 6, 7],
    'age': [25, np.nan, 30, 45, 50, 50, 22, np.nan],
    'salary': [50000, 60000, 55000, 80000, 90000, 90000, np.nan, 45000],
    'department': ['IT', 'HR', 'IT', 'Marketing', 'HR', 'HR', 'Marketing', 'IT'],
    'is_active': [True, False, True, True, False, False, True, np.nan],
    'target': [0, 1, 0, 1, 1, 1, 0, 0]
}

df = pd.DataFrame(data)
df.to_csv('example_dataset.csv', index=False)
print("Created example_dataset.csv")
