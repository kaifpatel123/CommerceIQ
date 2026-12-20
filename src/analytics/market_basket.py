"""Extract transaction-product lines from PostgreSQL for market basket analysis."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

from src.database.connection import create_database_engine

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "market_basket_transactions.csv"
)

TRANSACTION_PRODUCT_QUERY = text(
    """
    SELECT
        i.invoice_number AS transaction_id,
        ii.stockcode,
        p.description,
        ii.source_description,
        ii.quantity,
        ii.revenue,
        ii.source_row_number,
        ii.source_invoiced_at
    FROM invoice_items AS ii
    JOIN invoices AS i ON i.invoice_id = ii.invoice_id
    JOIN products AS p ON p.stockcode = ii.stockcode
    ORDER BY ii.source_row_number
    """
)

TRANSACTION_PRODUCT_COLUMNS = (
    "transaction_id",
    "stockcode",
    "description",
    "source_description",
    "quantity",
    "revenue",
    "source_row_number",
    "source_invoiced_at",
)


def validate_transaction_product_data(
    transaction_products: pd.DataFrame,
) -> pd.DataFrame:
    """Validate extracted rows and return them in deterministic source order."""
    missing_columns = set(TRANSACTION_PRODUCT_COLUMNS).difference(
        transaction_products.columns
    )
    if missing_columns:
        raise ValueError(
            "Transaction-product data is missing required columns: "
            + ", ".join(sorted(missing_columns))
        )
    if transaction_products.empty:
        raise ValueError("Transaction-product extraction returned no rows.")

    data = transaction_products.loc[:, list(TRANSACTION_PRODUCT_COLUMNS)].copy()
    for column in (
        "transaction_id",
        "stockcode",
        "source_row_number",
        "source_invoiced_at",
    ):
        if data[column].isna().any():
            raise ValueError(f"Transaction-product data contains a missing {column}.")
    if data["source_row_number"].duplicated().any():
        raise ValueError("source_row_number must be unique for each extracted row.")

    quantity = pd.to_numeric(data["quantity"], errors="raise")
    if quantity.isna().any() or (quantity <= 0).any():
        raise ValueError("Extracted quantities must be positive.")
    revenue = pd.to_numeric(data["revenue"], errors="raise")
    if revenue.isna().any() or (revenue <= 0).any():
        raise ValueError("Extracted revenue values must be positive.")

    data["quantity"] = quantity.astype("int64")
    return data.sort_values("source_row_number", kind="stable").reset_index(
        drop=True
    )


def extract_transaction_product_data(engine: Engine) -> pd.DataFrame:
    """Extract and validate one row per source invoice-item row."""
    transaction_products = pd.read_sql_query(TRANSACTION_PRODUCT_QUERY, engine)
    return validate_transaction_product_data(transaction_products)


def main(argv: Sequence[str] | None = None) -> int:
    """Write the PostgreSQL transaction-product extract to CSV."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help="Output CSV path.",
    )
    args = parser.parse_args(argv)
    output_path = args.output
    if not output_path.is_absolute():
        output_path = PROJECT_ROOT / output_path

    engine = create_database_engine()
    try:
        transaction_products = extract_transaction_product_data(engine)
    finally:
        engine.dispose()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    transaction_products.to_csv(output_path, index=False)
    print(
        f"Wrote {len(transaction_products):,} transaction-product rows across "
        f"{transaction_products['transaction_id'].nunique():,} transactions "
        f"to {output_path}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
