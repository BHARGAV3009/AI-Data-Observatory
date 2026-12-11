"""Inference contract checks using a tiny local estimator fixture."""

import tempfile
import unittest
from pathlib import Path

import joblib
import pandas as pd

from service.inference import load_model_bundle, score_frame, score_uploaded_file


class FixtureModel:
    def predict_proba(self, features):
        values = features["Amount"].to_numpy(dtype=float)
        positive = (values / 100).clip(0, 1)
        return pd.DataFrame({"genuine": 1 - positive, "fraud": positive}).to_numpy()


class InferenceTests(unittest.TestCase):
    def setUp(self):
        self.bundle = {
            "model": FixtureModel(),
            "metadata": {
                "modelVersion": "test-v1",
                "modelName": "fixture",
                "featureColumns": ["V1", "Amount"],
                "threshold": 0.5,
                "caveat": "Test fixture only.",
            },
        }

    def test_scores_required_features_and_ignores_target_and_time(self):
        frame = pd.DataFrame({"Class": [0, 1], "Time": [1, 2], "Amount": [10, 90], "V1": [0, 1]})
        result = score_frame(frame, self.bundle)
        self.assertEqual(result["modelVersion"], "test-v1")
        self.assertEqual(result["rowsScored"], 2)
        self.assertEqual(result["flaggedCount"], 1)
        self.assertEqual(result["topCandidates"][0]["rowNumber"], 3)

    def test_rejects_missing_or_non_numeric_features(self):
        with self.assertRaisesRegex(ValueError, "missing required fraud model features"):
            score_frame(pd.DataFrame({"Amount": [1]}), self.bundle)
        with self.assertRaisesRegex(ValueError, "finite numeric values"):
            score_frame(pd.DataFrame({"V1": ["bad"], "Amount": [10]}), self.bundle)

    def test_loads_bundle_and_scores_only_uuid_named_upload(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            artifact = root / "model.joblib"
            joblib.dump(self.bundle, artifact)
            loaded = load_model_bundle(artifact)
            self.assertEqual(loaded["metadata"]["modelVersion"], "test-v1")

            file_name = "12345678-1234-1234-1234-1234567890ab.csv"
            (root / file_name).write_text("V1,Amount\n0,90\n", encoding="utf-8")
            result = score_uploaded_file(file_name, root, loaded)
            self.assertEqual(result["flaggedCount"], 1)
            with self.assertRaisesRegex(ValueError, "Invalid stored dataset reference"):
                score_uploaded_file("..\\outside.csv", root, loaded)


if __name__ == "__main__":
    unittest.main()
