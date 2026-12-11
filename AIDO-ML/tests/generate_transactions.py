import numpy as np
import pandas as pd

np.random.seed(42)

n = 1000

transaction_ids = np.arange(1, n+1)

amount = np.random.randint(100, 100000, n)

transaction_hour = np.random.randint(0, 24, n)

costumer_age = np.random.randint(18, 70, n)

location_risk = np.random.uniform(0, 1, n)