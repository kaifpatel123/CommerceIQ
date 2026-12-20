"""Offline tests for ETL validation and normalization."""

from __future__ import annotations

import unittest

import pandas as pd

from src.data.load_to_postgres import prepare_dataframe


def transaction(
    invoice: str = "100001",
    stockcode: str = "A1",
    description: str | None = "ITEM",
    quantity: int = 1,
    invoicedate: str = "2011-01-01 10:00:00",
    price: float = 1.25,
    customer_id: int | None = 10,
    country: str = "United Kingdom",
    revenue: float = 1.25,
) -> dict[str, object]:
    return {
        "invoice": invoice,
        "stockcode": stockcode,
        "description": description,
        "quantity": quantity,
        "invoicedate": invoicedate,
        "price": price,
        "customer_id": customer_id,
        "country": country,
        "revenue": revenue,
    }


class PrepareDataFrameTests(unittest.TestCase):
    def test_exact_duplicate_rows_are_preserved_with_distinct_source_keys(self) -> None:
        row = transaction()
        prepared = prepare_dataframe(pd.DataFrame([row, row]))

        self.assertEqual(len(prepared.transactions), 2)
        self.assertEqual(
            prepared.transactions["source_row_number"].tolist(),
            [1, 2],
        )

    def test_missing_customer_is_preserved_as_nullable_invoice_key(self) -> None:
        prepared = prepare_dataframe(
            pd.DataFrame([transaction(customer_id=None)])
        )

        self.assertEqual(len(prepared.transactions), 1)
        self.assertTrue(pd.isna(prepared.invoices.loc[0, "customer_id"]))
        self.assertEqual(len(prepared.customers), 0)

    def test_mil_prices_and_exact_line_timestamps_are_retained(self) -> None:
        rows = [
            transaction(
                price=0.001,
                quantity=1,
                revenue=0.001,
                invoicedate="2011-01-01 10:00:00",
            ),
            transaction(
                price=0.001,
                quantity=1,
                revenue=0.001,
                invoicedate="2011-01-01 10:01:00",
            ),
        ]
        prepared = prepare_dataframe(pd.DataFrame(rows))

        self.assertEqual(prepared.transactions["unit_price_mills"].tolist(), [1, 1])
        self.assertEqual(prepared.transactions["revenue_mills"].tolist(), [1, 1])
        self.assertEqual(
            prepared.invoices.loc[0, "invoice_date"],
            pd.Timestamp("2011-01-01 10:00:00"),
        )
        self.assertEqual(
            prepared.transactions["source_invoiced_at"].tolist(),
            [
                pd.Timestamp("2011-01-01 10:00:00"),
                pd.Timestamp("2011-01-01 10:01:00"),
            ],
        )

    def test_product_uses_canonical_description_but_retains_source_variants(self) -> None:
        rows = [
            transaction(description="ITEM CURRENT"),
            transaction(description="ITEM CURRENT", invoice="100002"),
            transaction(description="ITEM LEGACY", invoice="100003"),
        ]
        prepared = prepare_dataframe(pd.DataFrame(rows))

        self.assertEqual(prepared.products.loc[0, "description"], "ITEM CURRENT")
        self.assertEqual(
            prepared.transactions["source_description"].tolist(),
            ["ITEM CURRENT", "ITEM CURRENT", "ITEM LEGACY"],
        )

    def test_missing_descriptions_do_not_override_available_product_text(self) -> None:
        rows = [
            transaction(description=None, invoice=f"10000{index}")
            for index in range(1, 4)
        ]
        rows.extend(
            [
                transaction(description="ITEM", invoice="100004"),
                transaction(description="ITEM", invoice="100005"),
            ]
        )
        prepared = prepare_dataframe(pd.DataFrame(rows))

        self.assertEqual(prepared.products.loc[0, "description"], "ITEM")
        self.assertEqual(
            prepared.transactions["source_description"].tolist(),
            [None, None, None, "ITEM", "ITEM"],
        )

    def test_product_with_only_missing_descriptions_remains_valid(self) -> None:
        prepared = prepare_dataframe(
            pd.DataFrame([transaction(description=None)])
        )

        self.assertEqual(len(prepared.products), 1)
        self.assertIsNone(prepared.products.loc[0, "description"])

    def test_invalid_quantity_is_reported_as_a_rejection(self) -> None:
        prepared = prepare_dataframe(
            pd.DataFrame(
                [
                    transaction(invoice="100001"),
                    transaction(invoice="100002", quantity=0, revenue=0),
                ]
            )
        )

        self.assertEqual(len(prepared.transactions), 1)
        self.assertEqual(len(prepared.rejected), 1)
        self.assertIn(
            "quantity must be a positive 32-bit integer",
            prepared.rejected.iloc[0]["rejection_reasons"],
        )

    def test_all_invalid_rows_are_returned_for_rejection_reporting(self) -> None:
        prepared = prepare_dataframe(
            pd.DataFrame([transaction(quantity=0, revenue=0)])
        )

        self.assertTrue(prepared.transactions.empty)
        self.assertEqual(len(prepared.rejected), 1)

    def test_invoice_date_conflict_rejects_all_lines_of_that_invoice(self) -> None:
        prepared = prepare_dataframe(
            pd.DataFrame(
                [
                    transaction(invoicedate="2011-01-01 10:00:00"),
                    transaction(invoicedate="2011-01-02 10:00:00"),
                    transaction(invoice="100002", invoicedate="2011-01-03 10:00:00"),
                ]
            )
        )

        self.assertEqual(len(prepared.transactions), 1)
        self.assertEqual(len(prepared.rejected), 2)
        self.assertTrue(
            prepared.rejected["rejection_reasons"]
            .str.contains("invoice has inconsistent date")
            .all()
        )


if __name__ == "__main__":
    unittest.main()
