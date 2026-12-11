import numpy as np
from sklearn.ensemble import IsolationForest


def create_isolation_forest(
    n_estimators: int = 100,
    contamination: float | str = "auto",
    random_state: int = 42
) -> IsolationForest:
    """Create an Isolation Forest model with the given configuration.

    Args:
        n_estimators: Number of trees in the forest.
        contamination: Expected proportion of anomalies in the data,
            or 'auto' to use the sklearn default offset.
        random_state: Seed for reproducibility.

    Returns:
        An unfitted IsolationForest instance.
    """
    model = IsolationForest(
        n_estimators=n_estimators,
        contamination=contamination,
        random_state=random_state,
        n_jobs=-1
    )
    return model


def train_isolation_forest(model: IsolationForest, X_train) -> IsolationForest:
    """Fit the Isolation Forest on training data.

    Args:
        model: An unfitted IsolationForest instance.
        X_train: Training features (DataFrame or 2-D array).

    Returns:
        The fitted model (same object, mutated in place).
    """
    model.fit(X_train)
    return model


def predict_anomalies(model: IsolationForest, X) -> np.ndarray:
    """Generate binary predictions: 1 = normal, -1 = anomaly.

    Args:
        model: A fitted IsolationForest.
        X: Feature data to predict on.

    Returns:
        NumPy array of predictions (1 or -1).
    """
    predictions = model.predict(X)
    return predictions


def get_anomaly_scores(model: IsolationForest, X) -> np.ndarray:
    """Compute anomaly scores using the model's decision function.

    Lower scores indicate more anomalous observations.
    Negative scores are classified as anomalies under the default threshold.

    Args:
        model: A fitted IsolationForest.
        X: Feature data to score.

    Returns:
        NumPy array of anomaly scores (one per row).
    """
    scores = model.decision_function(X)
    return scores


def predict_with_threshold(scores: np.ndarray, threshold: float) -> np.ndarray:
    """Classify observations as anomalous based on a custom score threshold.

    A record is classified as anomalous (1) when its anomaly score
    is strictly below the threshold, and normal (0) otherwise.

    Note: The output uses 0/1 encoding (not sklearn's 1/-1) so it can
    be compared directly against binary ground-truth labels like
    Class (0 = genuine, 1 = fraud).

    Args:
        scores: Anomaly scores from get_anomaly_scores().
        threshold: Score cutoff. Records below this are flagged.

    Returns:
        NumPy array of binary predictions (0 = normal, 1 = anomaly).
    """
    predictions = (scores < threshold).astype(int)
    return predictions


def summarize_anomalies(predictions: np.ndarray, encoding: str = "sklearn") -> dict:
    """Summarize prediction counts for a given encoding scheme.

    Args:
        predictions: Array of predictions.
        encoding: Which value scheme the predictions use.
            'sklearn' — 1 = normal, -1 = anomaly (from predict_anomalies).
            'binary'  — 0 = normal,  1 = anomaly (from predict_with_threshold).

    Returns:
        Dict with total_records, normal_records, anomalous_records,
        and anomaly_percentage.

    Raises:
        ValueError: If encoding is not 'sklearn' or 'binary'.
    """
    if encoding not in ("sklearn", "binary"):
        raise ValueError(
            f"encoding must be 'sklearn' or 'binary', got '{encoding}'"
        )

    total_records = len(predictions)

    if total_records == 0:
        return {
            "total_records": 0,
            "normal_records": 0,
            "anomalous_records": 0,
            "anomaly_percentage": 0.0,
        }

    if encoding == "sklearn":
        anomaly_count = int((predictions == -1).sum())
        normal_count = int((predictions == 1).sum())
    else:  # binary
        anomaly_count = int((predictions == 1).sum())
        normal_count = int((predictions == 0).sum())

    anomaly_percentage = (anomaly_count / total_records) * 100

    return {
        "total_records": int(total_records),
        "normal_records": int(normal_count),
        "anomalous_records": int(anomaly_count),
        "anomaly_percentage": float(anomaly_percentage),
    }
