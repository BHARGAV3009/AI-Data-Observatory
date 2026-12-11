import unittest

import numpy as np
import pandas as pd

from anomaly_scan import scan_dataset


class AnomalyScanTests(unittest.TestCase):
    def test_returns_explainable_scores_and_row_numbers(self):
        frame = pd.DataFrame({
            "x": [0.0] * 29 + [100.0],
            "y": [0.0] * 29 + [-100.0],
        })
        result = scan_dataset(frame, ["x", "y"])
        self.assertEqual(result["rowsScanned"], 30)
        self.assertEqual(result["columns"], ["x", "y"])
        self.assertGreaterEqual(result["anomalyCount"], 1)
        self.assertEqual(result["sampleAnomalies"][0]["rowNumber"], 31)
        self.assertIn("not fraud labels", result["caveat"])

    def test_rejects_insufficient_rows_and_non_numeric_columns(self):
        with self.assertRaisesRegex(ValueError, "20 rows"):
            scan_dataset(pd.DataFrame({"x": range(10), "y": range(10)}), ["x", "y"])
        with self.assertRaisesRegex(ValueError, "numeric values"):
            scan_dataset(pd.DataFrame({"x": ["text"] * 20, "y": range(20)}), ["x", "y"])

    def test_rejects_fewer_than_two_columns(self):
        with self.assertRaisesRegex(ValueError, "two numeric"):
            scan_dataset(pd.DataFrame({"x": range(20)}), ["x"])


if __name__ == "__main__":
    unittest.main()
