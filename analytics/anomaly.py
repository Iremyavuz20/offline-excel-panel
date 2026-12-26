"""Data quality and anomaly checks. Owner: Muhammed Fatih Erayman.

Each function receives the hardened DuckDB connection and returns a
pandas DataFrame that the UI can show directly. Keep these signatures,
because app.py and the tests already call them.
"""

import duckdb
import pandas as pd


def find_missing(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Missing values per column. Expected columns: column, missing_count, missing_percent.

    TODO (Muhammed Fatih)
    """
    return pd.DataFrame(columns=["column", "missing_count", "missing_percent"])


def find_duplicates(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Rows that appear more than once.

    TODO (Muhammed Fatih)
    """
    return pd.DataFrame()


def find_outliers(con: duckdb.DuckDBPyConnection, column: str, method: str = "iqr") -> pd.DataFrame:
    """Outlier rows for one numeric column. method: "iqr" or "zscore".

    TODO (Muhammed Fatih). Never put `column` straight into SQL text:
    check it against the real column names first (no SQL injection).
    """
    return pd.DataFrame()
