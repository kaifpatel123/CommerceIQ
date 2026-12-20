"""PostgreSQL connection configuration for CommerceIQ."""

from __future__ import annotations

import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import Engine, URL, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

LOGGER = logging.getLogger(__name__)
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def create_database_engine() -> Engine:
    """Create a SQLAlchemy engine from environment variables or the project .env."""
    load_dotenv(PROJECT_ROOT / ".env")

    required = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD")
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise ValueError(
            "Missing database configuration: "
            + ", ".join(missing)
            + ". Copy .env.example to .env and set the local credentials."
        )

    try:
        port = int(os.environ["DB_PORT"])
    except ValueError as exc:
        raise ValueError("DB_PORT must be a valid integer.") from exc
    if not 1 <= port <= 65_535:
        raise ValueError("DB_PORT must be between 1 and 65535.")

    url = URL.create(
        "postgresql+psycopg2",
        username=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        host=os.environ["DB_HOST"],
        port=port,
        database=os.environ["DB_NAME"],
    )
    return create_engine(url, pool_pre_ping=True, future=True)


def test_connection(engine: Engine) -> None:
    """Verify connectivity without including credentials in logs or errors."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        LOGGER.error("Database connection check failed (%s).", type(exc).__name__)
        raise RuntimeError(
            "Could not connect to PostgreSQL. Verify the server and local .env settings."
        ) from exc
