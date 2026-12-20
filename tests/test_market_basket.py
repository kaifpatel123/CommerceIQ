"""Tests for the PostgreSQL market basket source extract."""

from __future__ import annotations

import unittest

import pandas as pd

from src.analytics.market_basket import validate_transaction_product_data


def transaction_product(
    transaction_id: str = "100001",
    stockcode: str = "A1",
    source_row_number: int = 1,
    quantity: int = 1,
    revenue: float = 1.25,
) -> dict[str, object]:
    return {
        "transaction_id": transaction_id,
        "stockcode": stockcode,
        "description": "ITEM",
        "source_description": "ITEM",
        "quantity": quantity,
        "revenue": revenue,
        "source_row_number": source_row_number,
        "source_invoiced_at": "2011-01-01 10:00:00",
    }


class ValidateTransactionProductDataTests(unittest.TestCase):
    def test_preserves_rows_and_orders_them_by_source_row_number(self) -> None:
        data = pd.DataFrame(
            [
                transaction_product(source_row_number=2),
                transaction_product(source_row_number=1, stockcode="B2"),
            ]
        )

        validated = validate_transaction_product_data(data)

        self.assertEqual(len(validated), 2)
        self.assertEqual(validated["source_row_number"].tolist(), [1, 2])
        self.assertEqual(validated["stockcode"].tolist(), ["B2", "A1"])

    def test_rejects_duplicate_source_rows(self) -> None:
        data = pd.DataFrame(
            [
                transaction_product(source_row_number=1),
                transaction_product(source_row_number=1, stockcode="B2"),
            ]
        )

        with self.assertRaisesRegex(ValueError, "source_row_number must be unique"):
            validate_transaction_product_data(data)

    def test_rejects_missing_transaction_or_product_identifiers(self) -> None:
        data = pd.DataFrame([transaction_product(transaction_id=None)])

        with self.assertRaisesRegex(ValueError, "missing transaction_id"):
            validate_transaction_product_data(data)

    def test_rejects_non_positive_quantity(self) -> None:
        data = pd.DataFrame([transaction_product(quantity=0, revenue=0.0)])

        with self.assertRaisesRegex(ValueError, "quantities must be positive"):
            validate_transaction_product_data(data)

    def test_rejects_empty_extract(self) -> None:
        data = pd.DataFrame(
            columns=[
                "transaction_id",
                "stockcode",
                "description",
                "source_description",
                "quantity",
                "revenue",
                "source_row_number",
                "source_invoiced_at",
            ]
        )

        with self.assertRaisesRegex(ValueError, "returned no rows"):
            validate_transaction_product_data(data)


if __name__ == "__main__":
    unittest.main()
