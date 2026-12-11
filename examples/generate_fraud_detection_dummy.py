"""Generate deterministic, fictional rows for the AIDO fraud-scoring demo."""

import csv
import math
import random
from pathlib import Path


FEATURES = [f"V{index}" for index in range(1, 29)] + ["Amount"]
OUTPUT = Path(__file__).with_name("fraud_detection_dummy.csv")


def main() -> None:
    rng = random.Random(20261128)
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FEATURES)
        writer.writeheader()
        for row_index in range(100):
            row = {feature: rng.gauss(0, 1) for feature in FEATURES[:-1]}
            row["Amount"] = math.exp(rng.normalvariate(3.7, 0.9))
            if row_index >= 80:
                # Fictional high-deviation patterns make useful review candidates.
                row["V4"] = rng.uniform(3.5, 7.0)
                row["V10"] = rng.uniform(-8.0, -3.0)
                row["V12"] = rng.uniform(-9.0, -4.0)
                row["V14"] = rng.uniform(-12.0, -5.0)
                row["V11"] = rng.uniform(2.0, 6.0)
                row["Amount"] = rng.uniform(5.0, 1500.0)
            writer.writerow({key: f"{value:.6f}" for key, value in row.items()})
    print(f"Created {OUTPUT} with 100 fictional rows and the model's 29 required features.")


if __name__ == "__main__":
    main()
