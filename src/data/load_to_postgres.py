"""Load the cleaned CommerceIQ CSV into PostgreSQL without collapsing source rows."""

from __future__ import annotations

import argparse
import logging
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any, Iterable, Sequence

import numpy as np
import pandas as pd
from sqlalchemy import MetaData, Table, func, select
from sqlalchemy.engine import Connection, Engine
from sqlalchemy.dialects.postgresql import insert as pg_insert

from src.database.connection import create_database_engine, test_connection

LOGGER = logging.getLogger("commerceiq.etl")
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REQUIRED_COLUMNS = {
    "invoice",
    "stockcode",
    "description",
    "quantity",
    "invoicedate",
    "price",
    "customer_id",
    "country",
    "revenue",
}
MONEY_SCALE = Decimal("0.001")
DEFAULT_CHUNK_SIZE = 5_000


@dataclass
class PreparedDataset:
    """Validated row-level data and its normalized dimension/header records."""

    transactions: pd.DataFrame
    invoices: pd.DataFrame
    products: pd.DataFrame
    countries: pd.DataFrame
    customers: pd.DataFrame
    rejected: pd.DataFrame
    source_row_count: int


@dataclass
class LoadSummary:
    """Counts and totals from one load attempt."""

    source_rows: int
    valid_rows: int
    rejected_rows: int
    inserted_customers: int
    inserted_countries: int
    inserted_products: int
    inserted_invoices: int
    inserted_invoice_items: int
    imported_revenue: Decimal
    imported_units: int


def _append_reason(reasons: pd.Series, mask: pd.Series, message: str) -> None:
    """Append a validation reason to every selected row."""
    selected = mask.fillna(False)
    if not selected.any():
        return
    current = reasons.loc[selected].fillna("")
    reasons.loc[selected] = np.where(
        current.eq(""),
        message,
        current + "; " + message,
    )


def prepare_dataframe(frame: pd.DataFrame) -> PreparedDataset:
    """Validate and normalize source rows while preserving duplicate transactions."""
    missing_columns = sorted(REQUIRED_COLUMNS.difference(frame.columns))
    if missing_columns:
        raise ValueError(f"CSV is missing required columns: {', '.join(missing_columns)}")
    if frame.empty:
        raise ValueError("The source CSV contains no transaction rows.")

    source = frame.reset_index(drop=True).copy()
    source["_source_row_number"] = np.arange(1, len(source) + 1, dtype=np.int64)
    reasons = pd.Series("", index=source.index, dtype="string")

    for column in ("invoice", "stockcode"):
        source[column] = source[column].astype("string")
    source["country"] = source["country"].astype("string").str.strip()

    invoice_missing = source["invoice"].isna() | source["invoice"].str.strip().eq("")
    stockcode_missing = source["stockcode"].isna() | source["stockcode"].str.strip().eq("")
    country_missing = source["country"].isna() | source["country"].eq("")
    _append_reason(reasons, invoice_missing, "missing invoice number")
    _append_reason(reasons, stockcode_missing, "missing stock code")
    _append_reason(reasons, country_missing, "missing country")
    _append_reason(
        reasons,
        source["invoice"].str.len().gt(50),
        "invoice number exceeds 50 characters",
    )
    _append_reason(
        reasons,
        source["stockcode"].str.len().gt(50),
        "stock code exceeds 50 characters",
    )
    _append_reason(reasons, source["country"].str.len().gt(100), "country exceeds 100 characters")

    parsed_dates = pd.to_datetime(source["invoicedate"], errors="coerce")
    _append_reason(reasons, parsed_dates.isna(), "invalid invoice date")

    quantity = pd.to_numeric(source["quantity"], errors="coerce")
    price = pd.to_numeric(source["price"], errors="coerce")
    revenue = pd.to_numeric(source["revenue"], errors="coerce")
    quantity_finite_mask = pd.Series(
        np.isfinite(quantity.fillna(0).to_numpy(dtype=float)), index=source.index
    )
    price_finite_mask = pd.Series(
        np.isfinite(price.fillna(0).to_numpy(dtype=float)), index=source.index
    )
    revenue_finite_mask = pd.Series(
        np.isfinite(revenue.fillna(0).to_numpy(dtype=float)), index=source.index
    )
    for column_name, values, finite in (
        ("quantity", quantity, quantity_finite_mask),
        ("unit price", price, price_finite_mask),
        ("revenue", revenue, revenue_finite_mask),
    ):
        _append_reason(reasons, values.isna() | ~finite, f"invalid {column_name}")

    quantity_finite = quantity.where(quantity_finite_mask, 0).fillna(0)
    _append_reason(
        reasons,
        (quantity_finite <= 0)
        | (quantity_finite % 1 != 0)
        | (quantity_finite > np.iinfo(np.int32).max),
        "quantity must be a positive 32-bit integer",
    )
    price_finite = price.where(price_finite_mask, 0).fillna(0)
    _append_reason(
        reasons,
        (price_finite <= 0) | (price_finite >= 1_000_000_000),
        "unit price is outside NUMERIC(12,3) range",
    )
    revenue_finite = revenue.where(revenue_finite_mask, 0).fillna(0)
    _append_reason(
        reasons,
        (revenue_finite <= 0) | (revenue_finite >= 100_000_000_000),
        "revenue is outside NUMERIC(14,3) range",
    )

    safe_price = price_finite.where(
        (price_finite > 0) & (price_finite < 1_000_000_000), 0
    )
    price_mills_float = np.rint(safe_price.to_numpy(dtype=float) * 1_000)
    price_precision_bad = pd.Series(
        np.abs(safe_price.to_numpy(dtype=float) * 1_000 - price_mills_float) > 1e-6,
        index=source.index,
    )
    _append_reason(reasons, price_precision_bad, "unit price has more than three decimal places")

    safe_quantity = quantity_finite.where(
        quantity_finite.between(0, np.iinfo(np.int32).max), 0
    )
    quantity_int = safe_quantity.round().astype("int64")
    price_mills = pd.Series(price_mills_float.astype("int64"), index=source.index)
    max_revenue_mills = 99_999_999_999_999
    revenue_out_of_range = (price_mills > 0) & (
        quantity_int > max_revenue_mills // price_mills.where(price_mills > 0, 1)
    )
    _append_reason(reasons, revenue_out_of_range, "line revenue is outside NUMERIC(14,3) range")
    safe_revenue_quantity = quantity_int.where(~revenue_out_of_range, 0)
    expected_revenue_mills = safe_revenue_quantity * price_mills
    revenue_mismatch = pd.Series(
        np.abs(revenue_finite.to_numpy(dtype=float) * 1_000 - expected_revenue_mills.to_numpy())
        > 1e-3,
        index=source.index,
    )
    _append_reason(
        reasons,
        revenue_mismatch,
        "revenue does not equal quantity multiplied by unit price",
    )

    customer_raw = source["customer_id"]
    customer_text = customer_raw.astype("string").str.strip()
    customer_missing = customer_raw.isna() | customer_text.eq("")
    customer_number = pd.to_numeric(customer_raw, errors="coerce")
    customer_finite = pd.Series(
        np.isfinite(customer_number.fillna(0).to_numpy(dtype=float)),
        index=source.index,
    )
    customer_invalid = (
        (~customer_missing & customer_number.isna())
        | (~customer_missing & ~customer_finite)
        | (~customer_missing & customer_number.fillna(0).mod(1).ne(0))
        | (~customer_missing & customer_number.fillna(0).lt(0))
        | (~customer_missing & customer_number.fillna(0).ge(9_223_372_036_854_775_808))
    )
    _append_reason(reasons, customer_invalid, "customer ID must be a nullable BIGINT")

    # Invoice headers are date-granular in this source; retain the exact timestamp
    # for each item and use the earliest timestamp as the header timestamp.
    customer_key = (
        customer_number.where(~customer_invalid)
        .round()
        .astype("Int64")
        .astype("string")
        .fillna("<NULL>")
    )
    context = pd.DataFrame(
        {
            "invoice": source["invoice"],
            "calendar_date": parsed_dates.dt.normalize(),
            "customer_key": customer_key,
            "country": source["country"],
        },
        index=source.index,
    )
    context = context.loc[
        ~invoice_missing & parsed_dates.notna() & ~country_missing
    ]
    invoice_variation = context.groupby("invoice", dropna=False).agg(
        dates=("calendar_date", "nunique"),
        customers=("customer_key", "nunique"),
        countries=("country", "nunique"),
    )
    inconsistent_invoices = invoice_variation.index[
        invoice_variation.gt(1).any(axis=1)
    ]
    invoice_conflict = source["invoice"].isin(inconsistent_invoices)
    _append_reason(
        reasons,
        invoice_conflict,
        "invoice has inconsistent date, customer ID, or country",
    )

    rejected_mask = reasons.ne("")
    rejected = source.loc[rejected_mask].copy()
    rejected["rejection_reasons"] = reasons.loc[rejected_mask]
    valid = source.loc[~rejected_mask].copy()

    valid["_invoicedate"] = parsed_dates.loc[valid.index]
    valid["_customer_id"] = pd.Series(pd.NA, index=valid.index, dtype="Int64")
    has_customer = ~customer_missing.loc[valid.index]
    valid.loc[has_customer, "_customer_id"] = (
        customer_number.loc[valid.index[has_customer]].astype("int64")
    )
    valid["quantity"] = quantity_int.loc[valid.index].astype("int64")
    valid["_unit_price_mills"] = price_mills.loc[valid.index].astype("int64")
    valid["_revenue_mills"] = expected_revenue_mills.loc[valid.index].astype("int64")
    valid["source_description"] = valid["description"].map(
        lambda value: None
        if pd.isna(value) or not str(value).strip()
        else str(value)
    )

    invoice_records = (
        valid.groupby("invoice", sort=True, as_index=False)
        .agg(
            invoice_date=("_invoicedate", "min"),
            customer_id=("_customer_id", "first"),
            country=("country", "first"),
        )
    )

    description_counts = (
        valid.loc[valid["source_description"].notna()]
        .groupby(["stockcode", "source_description"])
        .size()
        .rename("frequency")
        .reset_index()
    )
    if not description_counts.empty:
        description_counts["_description_sort"] = description_counts[
            "source_description"
        ]
    if description_counts.empty:
        canonical_descriptions = pd.DataFrame(
            columns=["stockcode", "description"]
        )
    else:
        canonical_descriptions = (
            description_counts.sort_values(
                ["stockcode", "frequency", "_description_sort"],
                ascending=[True, False, True],
            )
            .drop_duplicates("stockcode")
            .loc[:, ["stockcode", "source_description"]]
            .rename(columns={"source_description": "description"})
            .reset_index(drop=True)
        )
    products = (
        valid[["stockcode"]]
        .drop_duplicates()
        .merge(canonical_descriptions, on="stockcode", how="left")
        .reset_index(drop=True)
    )
    products["description"] = products["description"].astype(object).where(
        products["description"].notna(), None
    )
    countries = (
        valid[["country"]]
        .drop_duplicates()
        .sort_values("country")
        .rename(columns={"country": "country_name"})
        .reset_index(drop=True)
    )
    customers = (
        valid.loc[valid["_customer_id"].notna(), ["_customer_id"]]
        .drop_duplicates()
        .sort_values("_customer_id")
        .rename(columns={"_customer_id": "customer_id"})
        .reset_index(drop=True)
    )
    transactions = valid.loc[
        :,
        [
            "_source_row_number",
            "invoice",
            "stockcode",
            "source_description",
            "_invoicedate",
            "quantity",
            "_unit_price_mills",
            "_revenue_mills",
        ],
    ].rename(
        columns={
            "_source_row_number": "source_row_number",
            "_invoicedate": "source_invoiced_at",
            "_unit_price_mills": "unit_price_mills",
            "_revenue_mills": "revenue_mills",
        }
    ).reset_index(drop=True)

    return PreparedDataset(
        transactions=transactions,
        invoices=invoice_records,
        products=products,
        countries=countries,
        customers=customers,
        rejected=rejected,
        source_row_count=len(source),
    )


def prepare_csv(csv_path: Path) -> PreparedDataset:
    """Read the Phase 3 cleaned CSV with identifiers preserved as strings."""
    frame = pd.read_csv(
        csv_path,
        dtype={"invoice": str, "stockcode": str},
        low_memory=False,
    )
    return prepare_dataframe(frame)


def _chunks(values: Sequence[Any], chunk_size: int) -> Iterable[Sequence[Any]]:
    for start in range(0, len(values), chunk_size):
        yield values[start : start + chunk_size]


def _bulk_insert_ignore(
    connection: Connection,
    table: Table,
    rows: list[dict[str, Any]],
    conflict_column: str,
    returning_column: str,
    chunk_size: int,
) -> tuple[int, set[Any]]:
    """Insert rows without overwriting existing natural keys."""
    inserted_count = 0
    inserted_keys: set[Any] = set()
    for batch in _chunks(rows, chunk_size):
        statement = (
            pg_insert(table)
            .values(list(batch))
            .on_conflict_do_nothing(index_elements=[table.c[conflict_column]])
            .returning(table.c[returning_column])
        )
        keys = {row[0] for row in connection.execute(statement).fetchall()}
        inserted_count += len(keys)
        inserted_keys.update(keys)
    return inserted_count, inserted_keys


def _fetch_by_keys(
    connection: Connection,
    table: Table,
    key_column: str,
    keys: Sequence[Any],
    selected_columns: Sequence[str],
    chunk_size: int,
) -> dict[Any, dict[str, Any]]:
    results: dict[Any, dict[str, Any]] = {}
    columns = [table.c[name] for name in selected_columns]
    for batch in _chunks(list(keys), chunk_size):
        rows = connection.execute(
            select(*columns).where(table.c[key_column].in_(batch))
        ).mappings()
        for row in rows:
            results[row[key_column]] = dict(row)
    return results


def _optional_int(value: Any) -> int | None:
    return None if pd.isna(value) else int(value)


def _decimal_from_mills(value: int) -> Decimal:
    return (Decimal(int(value)) * MONEY_SCALE).quantize(MONEY_SCALE)


def _load_prepared_dataset(
    prepared: PreparedDataset,
    engine: Engine,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
) -> LoadSummary:
    """Load dimensions, invoices, and source rows atomically and idempotently."""
    if chunk_size < 1:
        raise ValueError("chunk_size must be greater than zero.")

    metadata = MetaData()
    with engine.begin() as connection:
        customers = Table("customers", metadata, autoload_with=connection)
        countries = Table("countries", metadata, autoload_with=connection)
        products = Table("products", metadata, autoload_with=connection)
        invoices = Table("invoices", metadata, autoload_with=connection)
        invoice_items = Table("invoice_items", metadata, autoload_with=connection)
        existing_item_count = int(
            connection.execute(
                select(func.count()).select_from(invoice_items)
            ).scalar_one()
        )
        if existing_item_count not in (0, len(prepared.transactions)):
            raise ValueError(
                "The database contains a different number of imported source rows. "
                "This ETL supports reruns of one immutable CSV snapshot; no records "
                "were committed."
            )

        country_rows = prepared.countries.to_dict(orient="records")
        inserted_countries, _ = _bulk_insert_ignore(
            connection, countries, country_rows, "country_name", "country_id", chunk_size
        )
        country_map = {
            row.country_name: row.country_id
            for row in connection.execute(
                select(countries.c.country_name, countries.c.country_id)
            )
        }

        customer_rows = [
            {"customer_id": int(value)}
            for value in prepared.customers["customer_id"].tolist()
        ]
        inserted_customers, _ = _bulk_insert_ignore(
            connection, customers, customer_rows, "customer_id", "customer_id", chunk_size
        )

        product_rows = prepared.products.to_dict(orient="records")
        inserted_products, _ = _bulk_insert_ignore(
            connection, products, product_rows, "stockcode", "stockcode", chunk_size
        )
        product_map = _fetch_by_keys(
            connection,
            products,
            "stockcode",
            prepared.products["stockcode"].tolist(),
            ("stockcode", "description"),
            chunk_size,
        )
        for row in product_rows:
            existing = product_map[row["stockcode"]]
            if existing["description"] != row["description"]:
                raise ValueError(
                    "An existing product description conflicts with this source snapshot "
                    f"for stock code {row['stockcode']!r}; no records were committed."
                )

        invoice_rows: list[dict[str, Any]] = []
        invoice_expectations: dict[str, dict[str, Any]] = {}
        for row in prepared.invoices.itertuples(index=False):
            invoice_number = str(row.invoice)
            expected = {
                "invoice_number": invoice_number,
                "invoice_date": pd.Timestamp(row.invoice_date).to_pydatetime(),
                "customer_id": _optional_int(row.customer_id),
                "country_id": country_map[row.country],
            }
            invoice_rows.append(expected)
            invoice_expectations[invoice_number] = expected

        inserted_invoices, _ = _bulk_insert_ignore(
            connection,
            invoices,
            invoice_rows,
            "invoice_number",
            "invoice_id",
            chunk_size,
        )
        existing_invoices = _fetch_by_keys(
            connection,
            invoices,
            "invoice_number",
            list(invoice_expectations),
            ("invoice_number", "invoice_id", "invoice_date", "customer_id", "country_id"),
            chunk_size,
        )
        for invoice_number, expected in invoice_expectations.items():
            actual = existing_invoices[invoice_number]
            for field in ("invoice_date", "customer_id", "country_id"):
                if actual[field] != expected[field]:
                    raise ValueError(
                        "Existing invoice metadata conflicts with this source snapshot "
                        f"for invoice {invoice_number!r}; no records were committed."
                    )
        invoice_map = {
            invoice_number: row["invoice_id"]
            for invoice_number, row in existing_invoices.items()
        }
        LOGGER.info(
            "Dimensions ready: new customers=%d, countries=%d, products=%d, invoices=%d.",
            inserted_customers,
            inserted_countries,
            inserted_products,
            inserted_invoices,
        )

        inserted_items = 0
        transaction_records = prepared.transactions
        progress_interval = chunk_size * 10
        for offset in range(0, len(transaction_records), chunk_size):
            chunk = transaction_records.iloc[offset : offset + chunk_size]
            item_rows: list[dict[str, Any]] = []
            for row in chunk.itertuples(index=False):
                item_rows.append(
                    {
                        "invoice_id": invoice_map[str(row.invoice)],
                        "stockcode": str(row.stockcode),
                        "quantity": int(row.quantity),
                        "unit_price": _decimal_from_mills(row.unit_price_mills),
                        "revenue": _decimal_from_mills(row.revenue_mills),
                        "source_row_number": int(row.source_row_number),
                        "source_invoiced_at": pd.Timestamp(
                            row.source_invoiced_at
                        ).to_pydatetime(),
                        "source_description": row.source_description,
                    }
                )

            count, inserted_keys = _bulk_insert_ignore(
                connection,
                invoice_items,
                item_rows,
                "source_row_number",
                "source_row_number",
                chunk_size,
            )
            inserted_items += count

            skipped = [
                row for row in item_rows if row["source_row_number"] not in inserted_keys
            ]
            if skipped:
                existing_items = _fetch_by_keys(
                    connection,
                    invoice_items,
                    "source_row_number",
                    [row["source_row_number"] for row in skipped],
                    (
                        "source_row_number",
                        "invoice_id",
                        "stockcode",
                        "quantity",
                        "unit_price",
                        "revenue",
                        "source_invoiced_at",
                        "source_description",
                    ),
                    chunk_size,
                )
                for expected in skipped:
                    actual = existing_items.get(expected["source_row_number"])
                    if actual is None or any(
                        actual[field] != expected[field]
                        for field in expected
                        if field != "source_row_number"
                    ):
                        raise ValueError(
                            "An existing source-row key conflicts with this CSV at "
                            f"row {expected['source_row_number']}; no records were committed."
                        )
            processed = offset + len(chunk)
            if processed % progress_interval == 0 or processed == len(transaction_records):
                LOGGER.info(
                    "Verified invoice-item rows %d/%d; newly inserted in this run=%d.",
                    processed,
                    len(transaction_records),
                    inserted_items,
                )

    total_mills = int(prepared.transactions["revenue_mills"].sum())
    return LoadSummary(
        source_rows=prepared.source_row_count,
        valid_rows=len(prepared.transactions),
        rejected_rows=len(prepared.rejected),
        inserted_customers=inserted_customers,
        inserted_countries=inserted_countries,
        inserted_products=inserted_products,
        inserted_invoices=inserted_invoices,
        inserted_invoice_items=inserted_items,
        imported_revenue=_decimal_from_mills(total_mills),
        imported_units=int(prepared.transactions["quantity"].sum()),
    )


def _write_rejections(rejected: pd.DataFrame, output_path: Path) -> None:
    if rejected.empty:
        return
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rejected.to_csv(output_path, index=False)
    LOGGER.warning(
        "%d source rows were rejected; details saved to %s.",
        len(rejected),
        output_path,
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--csv",
        type=Path,
        default=PROJECT_ROOT / "data" / "processed" / "online_retail_clean.csv",
        help="Path to the cleaned Phase 3 CSV.",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=DEFAULT_CHUNK_SIZE,
        help="Maximum number of records per PostgreSQL insert batch.",
    )
    parser.add_argument(
        "--rejections",
        type=Path,
        default=PROJECT_ROOT / "reports" / "etl_rejections.csv",
        help="Path for any rejected source rows.",
    )
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    if not args.csv.is_file():
        parser.error(f"Cleaned CSV not found: {args.csv}")

    prepared = prepare_csv(args.csv)
    _write_rejections(prepared.rejected, args.rejections)
    LOGGER.info(
        "Extracted %d source rows; transformed %d valid rows and rejected %d.",
        prepared.source_row_count,
        len(prepared.transactions),
        len(prepared.rejected),
    )
    if prepared.transactions.empty:
        LOGGER.error("No valid transaction rows remain; nothing was loaded.")
        return 1

    engine = create_database_engine()
    try:
        test_connection(engine)
        summary = _load_prepared_dataset(prepared, engine, args.chunk_size)
    finally:
        engine.dispose()

    LOGGER.info(
        "Load complete: inserted customers=%d, countries=%d, products=%d, "
        "invoices=%d, invoice_items=%d; imported revenue=%s; imported units=%d. "
        "Rows already loaded with matching source keys were left unchanged.",
        summary.inserted_customers,
        summary.inserted_countries,
        summary.inserted_products,
        summary.inserted_invoices,
        summary.inserted_invoice_items,
        summary.imported_revenue,
        summary.imported_units,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
