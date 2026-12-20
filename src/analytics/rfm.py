"""Build customer-level Recency, Frequency, and Monetary features."""

from __future__ import annotations

import argparse
from datetime import date, datetime
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

from src.database.connection import create_database_engine

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REFERENCE_DATE = date(2011, 12, 10)

CUSTOMER_SUMMARY_QUERY = text(
    """
    SELECT
        i.customer_id,
        MAX(ii.source_invoiced_at)::date AS last_purchase_date,
        COUNT(DISTINCT i.invoice_id) AS frequency,
        SUM(ii.revenue) AS monetary
    FROM invoices AS i
    JOIN invoice_items AS ii ON ii.invoice_id = i.invoice_id
    WHERE i.customer_id IS NOT NULL
    GROUP BY i.customer_id
    ORDER BY i.customer_id
    """
)

SUMMARY_COLUMNS = (
    "customer_id",
    "last_purchase_date",
    "frequency",
    "monetary",
)
RFM_COLUMNS = ("customer_id", "recency", "frequency", "monetary")


def calculate_rfm_features(
    customer_summary: pd.DataFrame,
    reference_date: date = DEFAULT_REFERENCE_DATE,
) -> pd.DataFrame:
    """Calculate RFM values from one aggregated row per identified customer."""
    if isinstance(reference_date, datetime) or not isinstance(reference_date, date):
        raise TypeError("reference_date must be a datetime.date, not a datetime.")

    missing_columns = set(SUMMARY_COLUMNS).difference(customer_summary.columns)
    if missing_columns:
        raise ValueError(
            "Customer summary is missing required columns: "
            + ", ".join(sorted(missing_columns))
        )
    if customer_summary.empty:
        raise ValueError("Customer summary contains no identified customers.")

    summary = customer_summary.loc[:, SUMMARY_COLUMNS].copy()
    if summary["customer_id"].isna().any():
        raise ValueError("Customer summary contains a missing customer_id.")
    if summary["customer_id"].duplicated().any():
        raise ValueError("Customer summary must contain one row per customer_id.")

    last_purchase_dates = pd.to_datetime(
        summary["last_purchase_date"], errors="raise"
    )
    if last_purchase_dates.isna().any():
        raise ValueError("Customer summary contains a missing last_purchase_date.")
    if (last_purchase_dates.dt.date > reference_date).any():
        raise ValueError("reference_date cannot precede a customer's last purchase.")

    frequency = pd.to_numeric(summary["frequency"], errors="raise")
    if (
        frequency.isna().any()
        or (frequency < 1).any()
        or (frequency % 1 != 0).any()
    ):
        raise ValueError("Frequency must be a positive whole number of orders.")

    monetary = pd.to_numeric(summary["monetary"], errors="raise")
    monetary_values = monetary.to_numpy(dtype="float64")
    if monetary.isna().any() or not np.isfinite(monetary_values).all():
        raise ValueError("Monetary values must be finite numeric amounts.")

    recency = (pd.Timestamp(reference_date) - last_purchase_dates).dt.days
    features = pd.DataFrame(
        {
            "customer_id": pd.to_numeric(
                summary["customer_id"], errors="raise"
            ).astype("int64"),
            "recency": recency.astype("int64"),
            "frequency": frequency.astype("int64"),
            "monetary": monetary.astype("float64"),
        }
    )
    return (
        features.loc[:, RFM_COLUMNS]
        .sort_values("customer_id", kind="stable")
        .reset_index(drop=True)
    )


def build_rfm_features(
    engine: Engine,
    reference_date: date = DEFAULT_REFERENCE_DATE,
) -> pd.DataFrame:
    """Query PostgreSQL and return one Recency/Frequency/Monetary row per customer."""
    customer_summary = pd.read_sql_query(CUSTOMER_SUMMARY_QUERY, engine)
    return calculate_rfm_features(customer_summary, reference_date)


def main(argv: Sequence[str] | None = None) -> int:
    """Write the RFM feature table to a CSV file."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reference-date",
        type=date.fromisoformat,
        default=DEFAULT_REFERENCE_DATE,
        help="RFM analysis date in YYYY-MM-DD format (default: 2011-12-10).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "data" / "processed" / "rfm_features.csv",
        help="Output CSV path.",
    )
    args = parser.parse_args(argv)
    output_path = args.output
    if not output_path.is_absolute():
        output_path = PROJECT_ROOT / output_path

    engine = create_database_engine()
    try:
        features = build_rfm_features(engine, args.reference_date)
    finally:
        engine.dispose()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    features.to_csv(output_path, index=False)
    print(
        f"Wrote {len(features):,} customer RFM rows to {output_path} "
        f"(reference date: {args.reference_date.isoformat()})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
