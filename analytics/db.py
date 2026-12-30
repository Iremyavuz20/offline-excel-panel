"""Hardened in-memory DuckDB connection and KPI queries. Owner: Ahmet Talha Akyol.

Security rules from our Phase 2 analysis:
- in-memory only (":memory:"), nothing written to disk
- memory and thread limits
- autoinstall / autoload of extensions disabled (strict offline mode)
- enable_external_access = false: DuckDB cannot read files or the internet
- lock_configuration = true: the settings above cannot be changed later
- users never type raw SQL; only our own parameterised queries run
"""

from __future__ import annotations

import duckdb
import pandas as pd

from analytics import config

_NUMERIC_TYPE_PREFIXES = (
    "TINYINT",
    "SMALLINT",
    "INTEGER",
    "BIGINT",
    "HUGEINT",
    "UTINYINT",
    "USMALLINT",
    "UINTEGER",
    "UBIGINT",
    "UHUGEINT",
    "FLOAT",
    "DOUBLE",
    "DECIMAL",
)

NUMERIC_KPI_COLUMNS = [
    "column",
    "non_null_count",
    "null_count",
    "sum",
    "mean",
    "median",
    "min",
    "max",
]


def quote_identifier(name: str) -> str:
    """Safely quote a DuckDB SQL identifier (handles Turkish chars, spaces, quotes)."""
    escaped = str(name).replace('"', '""')
    return f'"{escaped}"'


def create_connection(df: pd.DataFrame) -> duckdb.DuckDBPyConnection:
    """Create a locked-down DuckDB connection with the DataFrame as table `data`."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError("create_connection expects a pandas DataFrame.")

    con = duckdb.connect(":memory:")
    con.execute(f"SET memory_limit = '{config.DUCKDB_MEMORY_LIMIT}'")
    con.execute(f"SET threads = {int(config.DUCKDB_THREADS)}")
    con.execute("SET autoinstall_known_extensions = false")
    con.execute("SET autoload_known_extensions = false")
    con.register(config.TABLE_NAME, df)
    con.execute("SET enable_external_access = false")
    con.execute("SET lock_configuration = true")
    return con


def get_columns(con: duckdb.DuckDBPyConnection) -> list[tuple[str, str]]:
    """Return [(column_name, duckdb_type), ...] for the registered table."""
    table = quote_identifier(config.TABLE_NAME)
    rows = con.execute(f"DESCRIBE {table}").fetchall()
    return [(row[0], row[1]) for row in rows]


def validate_column_name(con: duckdb.DuckDBPyConnection, column: str) -> str:
    """Verify `column` exists in the table and return its safely quoted SQL identifier."""
    valid_names = {name for name, _ in get_columns(con)}
    if column not in valid_names:
        raise ValueError(f"Unknown column: '{column}'.")
    return quote_identifier(column)


def _is_numeric_duckdb_type(dtype: str) -> bool:
    upper = dtype.upper()
    return any(upper.startswith(prefix) for prefix in _NUMERIC_TYPE_PREFIXES)


def get_numeric_columns(con: duckdb.DuckDBPyConnection) -> list[str]:
    """Return names of numeric columns in the registered table."""
    return [name for name, dtype in get_columns(con) if _is_numeric_duckdb_type(dtype)]


def basic_kpis(con: duckdb.DuckDBPyConnection) -> dict:
    """Row and column counts. Signature and return keys kept stable for app.py & smoke tests."""
    table = quote_identifier(config.TABLE_NAME)
    rows = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    cols = len(con.execute(f"SELECT * FROM {table} LIMIT 0").description)
    return {"rows": int(rows), "columns": int(cols)}


def numeric_kpis(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Vectorized DuckDB KPIs (sum, mean, median, min, max, nulls) per numeric column."""
    num_cols = get_numeric_columns(con)
    if not num_cols:
        return pd.DataFrame(columns=NUMERIC_KPI_COLUMNS)

    table = quote_identifier(config.TABLE_NAME)
    selects: list[str] = []
    params: list[str] = []

    for col in num_cols:
        qcol = quote_identifier(col)
        selects.append(
            f"""
            SELECT
                ? AS column,
                COUNT({qcol})::BIGINT AS non_null_count,
                (COUNT(*) - COUNT({qcol}))::BIGINT AS null_count,
                SUM(CAST({qcol} AS DOUBLE)) AS sum,
                AVG(CAST({qcol} AS DOUBLE)) AS mean,
                MEDIAN(CAST({qcol} AS DOUBLE)) AS median,
                MIN(CAST({qcol} AS DOUBLE)) AS min,
                MAX(CAST({qcol} AS DOUBLE)) AS max
            FROM {table}
            """
        )
        params.append(col)

    query = " UNION ALL ".join(selects)
    return con.execute(query, params).df()


def summary_kpis(con: duckdb.DuckDBPyConnection) -> dict:
    """Combined table-level and vectorized numeric KPIs for dashboard cards and summaries."""
    base = basic_kpis(con)
    columns = get_columns(con)
    table = quote_identifier(config.TABLE_NAME)

    if columns:
        null_exprs = " + ".join(
            f"(COUNT(*) - COUNT({quote_identifier(col)}))" for col, _ in columns
        )
        total_nulls = int(con.execute(f"SELECT ({null_exprs})::BIGINT FROM {table}").fetchone()[0])
    else:
        total_nulls = 0

    num_df = numeric_kpis(con)
    return {
        "rows": base["rows"],
        "columns": base["columns"],
        "total_nulls": total_nulls,
        "numeric_columns": num_df["column"].tolist(),
        "numeric_summary": num_df,
    }


def get_security_status(con: duckdb.DuckDBPyConnection) -> dict[str, str]:
    """Read active DuckDB hardening settings for verification and KVKK auditing."""
    keys = (
        "memory_limit",
        "threads",
        "enable_external_access",
        "lock_configuration",
        "autoinstall_known_extensions",
        "autoload_known_extensions",
    )
    placeholders = ", ".join("?" for _ in keys)
    rows = con.execute(
        f"SELECT name, value FROM duckdb_settings() WHERE name IN ({placeholders})",
        list(keys),
    ).fetchall()
    return {name: str(value) for name, value in rows}
