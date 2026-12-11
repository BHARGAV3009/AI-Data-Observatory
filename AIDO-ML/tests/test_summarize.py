"""Tests for summarize_anomalies() with explicit encoding parameter."""
import numpy as np
from src.models.isolation_forest import summarize_anomalies


def test_sklearn_mixed():
    """Mixed sklearn predictions: some normal (1), some anomaly (-1)."""
    preds = np.array([1, 1, -1, 1, -1])
    result = summarize_anomalies(preds, encoding="sklearn")
    assert result["total_records"] == 5
    assert result["normal_records"] == 3
    assert result["anomalous_records"] == 2
    assert abs(result["anomaly_percentage"] - 40.0) < 0.01
    print("PASS: test_sklearn_mixed")


def test_sklearn_all_normal():
    """All-normal sklearn predictions — the ambiguity case."""
    preds = np.array([1, 1, 1])
    result = summarize_anomalies(preds, encoding="sklearn")
    assert result["total_records"] == 3
    assert result["normal_records"] == 3
    assert result["anomalous_records"] == 0
    assert result["anomaly_percentage"] == 0.0
    print("PASS: test_sklearn_all_normal")


def test_sklearn_all_anomaly():
    """All-anomaly sklearn predictions."""
    preds = np.array([-1, -1, -1])
    result = summarize_anomalies(preds, encoding="sklearn")
    assert result["total_records"] == 3
    assert result["normal_records"] == 0
    assert result["anomalous_records"] == 3
    assert result["anomaly_percentage"] == 100.0
    print("PASS: test_sklearn_all_anomaly")


def test_binary_mixed():
    """Mixed binary predictions: some normal (0), some anomaly (1)."""
    preds = np.array([0, 0, 1, 0, 1])
    result = summarize_anomalies(preds, encoding="binary")
    assert result["total_records"] == 5
    assert result["normal_records"] == 3
    assert result["anomalous_records"] == 2
    assert abs(result["anomaly_percentage"] - 40.0) < 0.01
    print("PASS: test_binary_mixed")


def test_binary_all_normal():
    """All-normal binary predictions."""
    preds = np.array([0, 0, 0])
    result = summarize_anomalies(preds, encoding="binary")
    assert result["total_records"] == 3
    assert result["normal_records"] == 3
    assert result["anomalous_records"] == 0
    assert result["anomaly_percentage"] == 0.0
    print("PASS: test_binary_all_normal")


def test_binary_all_anomaly():
    """All-anomaly binary predictions — the ambiguity case."""
    preds = np.array([1, 1, 1])
    result = summarize_anomalies(preds, encoding="binary")
    assert result["total_records"] == 3
    assert result["normal_records"] == 0
    assert result["anomalous_records"] == 3
    assert result["anomaly_percentage"] == 100.0
    print("PASS: test_binary_all_anomaly")


def test_empty_predictions():
    """Empty predictions array."""
    preds = np.array([])
    result = summarize_anomalies(preds, encoding="sklearn")
    assert result["total_records"] == 0
    assert result["normal_records"] == 0
    assert result["anomalous_records"] == 0
    assert result["anomaly_percentage"] == 0.0
    print("PASS: test_empty_predictions (sklearn)")

    result2 = summarize_anomalies(preds, encoding="binary")
    assert result2["total_records"] == 0
    print("PASS: test_empty_predictions (binary)")


def test_default_encoding_is_sklearn():
    """Default encoding parameter should be 'sklearn'."""
    preds = np.array([1, 1, -1])
    result = summarize_anomalies(preds)  # no encoding argument
    assert result["anomalous_records"] == 1
    assert result["normal_records"] == 2
    print("PASS: test_default_encoding_is_sklearn")


def test_invalid_encoding_raises():
    """Invalid encoding values should raise ValueError."""
    preds = np.array([1, 0])
    raised = False
    try:
        summarize_anomalies(preds, encoding="wrong")
    except ValueError as e:
        raised = True
        assert "wrong" in str(e)
    assert raised, "Expected ValueError for invalid encoding"
    print("PASS: test_invalid_encoding_raises")


def test_ambiguity_resolved():
    """The critical case: predictions=[1,1,1] with DIFFERENT encodings
    must give different results."""
    preds = np.array([1, 1, 1])

    # In sklearn encoding, 1 means normal
    sklearn_result = summarize_anomalies(preds, encoding="sklearn")
    assert sklearn_result["normal_records"] == 3
    assert sklearn_result["anomalous_records"] == 0

    # In binary encoding, 1 means anomaly
    binary_result = summarize_anomalies(preds, encoding="binary")
    assert binary_result["normal_records"] == 0
    assert binary_result["anomalous_records"] == 3

    print("PASS: test_ambiguity_resolved")


def main():
    print("\n========== SUMMARIZE_ANOMALIES TESTS ==========\n")
    test_sklearn_mixed()
    test_sklearn_all_normal()
    test_sklearn_all_anomaly()
    test_binary_mixed()
    test_binary_all_normal()
    test_binary_all_anomaly()
    test_empty_predictions()
    test_default_encoding_is_sklearn()
    test_invalid_encoding_raises()
    test_ambiguity_resolved()
    print("\n========== ALL SUMMARIZE TESTS PASSED ==========\n")


if __name__ == "__main__":
    main()
