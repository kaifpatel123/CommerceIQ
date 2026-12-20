"""Tests for customer RFM feature engineering."""

from __future__ import annotations

import unittest
from datetime import date, datetime

import pandas as pd

from src.analytics.rfm import calculate_rfm_features


class CalculateRfmFeaturesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.reference_date = date(2011, 12, 10)
        self.customer_summary = pd.DataFrame(
            [
                {
                    "customer_id": 3,
                    "last_purchase_date": date(2011, 10, 10),
                    "frequency": 2,
                    "monetary": 200.0,
                },
                {
                    "customer_id": 1,
                    "last_purchase_date": date(2011, 12, 5),
                    "frequency": 20,
                    "monetary": 5000.0,
                },
                {
                    "customer_id": 2,
                    "last_purchase_date": date(2011, 11, 20),
                    "frequency": 8,
                    "monetary": 1500.0,
                },
            ]
        )

    def test_builds_one_sorted_row_per_customer_with_expected_rfm_values(self) -> None:
        features = calculate_rfm_features(
            self.customer_summary,
            self.reference_date,
        )

        self.assertEqual(
            list(features.columns),
            ["customer_id", "recency", "frequency", "monetary"],
        )
        self.assertEqual(features["customer_id"].tolist(), [1, 2, 3])
        self.assertEqual(features["recency"].tolist(), [5, 20, 61])
        self.assertEqual(features["frequency"].tolist(), [20, 8, 2])
        self.assertEqual(features["monetary"].tolist(), [5000.0, 1500.0, 200.0])

    def test_rejects_duplicate_customers(self) -> None:
        duplicate_summary = pd.concat(
            [self.customer_summary, self.customer_summary.iloc[[0]]],
            ignore_index=True,
        )

        with self.assertRaisesRegex(ValueError, "one row per customer_id"):
            calculate_rfm_features(duplicate_summary, self.reference_date)

    def test_rejects_reference_date_before_last_purchase(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot precede"):
            calculate_rfm_features(
                self.customer_summary,
                date(2011, 10, 9),
            )

    def test_requires_a_date_without_time(self) -> None:
        with self.assertRaisesRegex(TypeError, "datetime.date"):
            calculate_rfm_features(
                self.customer_summary,
                datetime(2011, 12, 10),
            )


if __name__ == "__main__":
    unittest.main()
