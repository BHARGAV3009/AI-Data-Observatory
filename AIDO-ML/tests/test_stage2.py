from src.models.isolation_forest import(
    create_isolation_forest,
    train_isolation_forest,
    predict_anomalies,
    summarize_anomalies
)

import pandas as pd
X_train = pd.DataFrame({
    'age': [25, 28, 30, 32, 27, 29, 31, 26],
    'salary': [30000, 35000, 40000, 42000, 32000, 38000, 41000, 31000]
})

model = create_isolation_forest()

model = train_isolation_forest(model, X_train)

X_test = pd.DataFrame({
    'age': [29, 30, 75],
    'salary': [38000, 40000, 5000000]
})

predictions = predict_anomalies(model, X_test)

print("Predictions: ", predictions)

scores = model.decision_function(X_test)

print("Predictions:", predictions)
print("Anomaly Scores:", scores)
print("Decision Threshold:", model.offset_)
summary = summarize_anomalies(predictions)
print(summary)