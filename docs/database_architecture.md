# CommerceIQ PostgreSQL Database Architecture

## 1. PostgreSQL selection

PostgreSQL provides relational integrity, exact decimal arithmetic, transactional bulk loading, and mature SQL analytics. Those capabilities fit CommerceIQ's invoice, customer, product, and geography data and support the later analytics phases.

## 2. Source-data profile

The Phase 3 cleaned CSV is `data/processed/online_retail_clean.csv`. Its inspected profile is:

- 1,041,670 source rows; 9 columns.
- 40,077 distinct invoice numbers, 5,878 non-null customer IDs, 4,917 stock codes, and 43 countries.
- 236,121 rows have a missing customer ID across 3,108 invoices. These invoices remain in the database with a nullable customer foreign key.
- 33,757 exact duplicate transaction rows exist. They are retained as separate item rows; they are not deduplicated.
- 82 invoices have multiple timestamps, but all their timestamps fall on the same calendar date. The invoice header stores the earliest timestamp; each original timestamp is retained on its item row.
- 623 stock codes have more than one source description. `products.description` stores a deterministic most-frequent non-empty description, and each row's original description is preserved in `invoice_items.source_description`.
- All rows in the inspected file have positive quantity, price, and revenue; quantity × price matches the source revenue.
- Eighteen unit prices have three decimal places, including prices of £0.001. The schema therefore uses `NUMERIC(12,3)` and `NUMERIC(14,3)` instead of two-decimal columns. This preserves valid source values and keeps line revenue equal to quantity × unit price.

## 3. Entity relationship diagram

```mermaid
erDiagram
    customers o|--o{ invoices : "customer may be unknown"
    countries ||--o{ invoices : "invoice country"
    invoices ||--|{ invoice_items : contains
    products ||--o{ invoice_items : identifies

    customers {
        BIGINT customer_id PK
    }
    countries {
        BIGINT country_id PK
        VARCHAR country_name UK
    }
    products {
        VARCHAR stockcode PK
        TEXT description
    }
    invoices {
        BIGINT invoice_id PK
        VARCHAR invoice_number UK
        TIMESTAMP invoice_date
        BIGINT customer_id FK
        BIGINT country_id FK
    }
    invoice_items {
        BIGINT item_id PK
        BIGINT invoice_id FK
        VARCHAR stockcode FK
        INTEGER quantity
        NUMERIC unit_price
        NUMERIC revenue
        BIGINT source_row_number UK
        TIMESTAMP source_invoiced_at
        TEXT source_description
    }
```

The schema is implemented in `sql/schema.sql`. Natural keys are retained (`invoice_number`, `customer_id`, `stockcode`, and `country_name`); invoices and countries also receive generated surrogate keys for foreign-key references.

## 4. Table design and normalization

- **customers:** one row per non-null source customer ID.
- **countries:** one row per country name, assigned an identity key.
- **products:** one row per stock code. The most frequent non-empty source description is selected deterministically as its canonical description; ties are broken lexicographically.
- **invoices:** one row per original invoice number, with a nullable customer reference and mandatory country reference. For this dataset, invoice dates are consistent by calendar date; the earliest source timestamp is used as the header timestamp.
- **invoice_items:** one row per valid input CSV row. A generated item ID is the primary key. `source_row_number` gives each original row a stable unique key without collapsing identical lines. Original timestamps and descriptions are retained here to preserve variations that cannot be represented on invoice/product headers.

Customers, countries, products, invoices, and line items are separated to reduce repeated attributes and enforce referential integrity. The source-row metadata fields are deliberate preservation/idempotency fields, not separate business entities.

Indexes cover invoice customer, country, and date lookups and invoice-item invoice, product, and original transaction-date joins. Unique/primary-key indexes also protect natural keys and source row keys.

## 5. Data migration and ETL

`src/data/load_to_postgres.py` implements extract, validate/transform, and load:

1. **Extract:** reads the cleaned CSV with invoice and stock codes as strings.
2. **Validate/transform:** validates required fields, numeric ranges, three-decimal price precision, and revenue calculation. Rows with invalid values are reported to `reports/etl_rejections.csv`; valid rows are retained. Invoice-level conflicts across date, customer, or country reject the affected invoice rows rather than silently selecting an arbitrary header.
3. **Normalize:** creates customer, country, product, invoice, and item records. Missing customers remain nullable. Missing descriptions remain nullable. Product description variants and row timestamps remain available at item level.
4. **Load:** inserts in dependency order in one transaction and uses bounded batches. Existing natural keys are not overwritten. The source row number makes rerunning the same CSV idempotent; an existing key with different values aborts the transaction. This ETL targets one immutable source snapshot; a changed dataset requires an explicitly planned migration.

The CSV is read into Pandas for full-file invoice consistency checks. Database writes are chunked. For machines with limited memory, a future streaming version can use a staging table to preserve cross-chunk invoice validation.

## 6. Database setup and execution

Install PostgreSQL and start its service. From the repository root, create a local virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create `.env` from the template and set a local database password. `.env` is ignored by Git:

```powershell
Copy-Item .env.example .env
```

Create the database and apply its schema (with PostgreSQL client tools available on `PATH`):

```powershell
createdb -U postgres commerceiq
psql -U postgres -d commerceiq -v ON_ERROR_STOP=1 -f sql/schema.sql
```

Load and validate:

```powershell
python -m src.data.load_to_postgres
python -m src.data.validate_database
psql -U postgres -d commerceiq -v ON_ERROR_STOP=1 -f sql/validation.sql
```

The ETL CLI accepts `--csv`, `--chunk-size`, and `--rejections` options. The validator accepts `--csv` and `--output`. Credentials are read from environment variables or the repository `.env`; credentials are never written to logs.

## 7. Validation methodology

`src/data/validate_database.py` independently transforms the cleaned CSV using the same acceptance and precision rules, then compares it to PostgreSQL:

- source item row count, invoice count, unique customer/product counts
- total quantity and exact three-decimal revenue
- missing-customer invoice count
- monthly revenue by original item timestamp
- foreign-key/business-rule integrity and invoice/item calendar-date consistency

The script writes actual observed comparison values and PASS/FAIL statuses to `reports/database_validation.md`. It exits non-zero on any mismatch. `sql/validation.sql` provides manual equivalents and additional country/product/customer rankings.

`sql/business_analytics.sql` contains runnable queries for overall KPIs, monthly revenue, top products by revenue and unit volume, country revenue, customer lifetime revenue, repeat customers, inactive customers, high-value inactive customers, and customer retention segments. Repeat customers are identified as customers with at least two distinct invoices. Retention segments use one order, 2–5 orders, 6–10 orders, and 11 or more orders. Inactive customers are defined using a 90-day cutoff relative to the dataset's latest transaction date; this cutoff is an explicit analysis assumption.

## 8. Security

- `.env.example` contains placeholders only; `.env` is Git-ignored.
- Database credentials are required from environment configuration and are not embedded in code or SQL.
- Connection errors are logged without formatting credential-bearing URLs.
- The ETL does not drop tables, truncate data, or overwrite existing natural-key records.
- Database access should use a least-privilege role in non-local environments; do not expose PostgreSQL directly to untrusted networks.

## 9. Future improvements

- Add a migration framework for schema evolution.
- Add a durable ETL batch manifest and source-file checksum for multi-snapshot history.
- Move to a staging-table/COPY workflow if source size grows beyond local-memory limits.
- Add integration tests against a disposable PostgreSQL instance and CI service container.
- Record import-run metadata, rejected-row counts, and schema version in an operational audit table if the model expands beyond the requested five business tables.
