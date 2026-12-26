"""Hardened in-memory DuckDB connection and KPI queries. Owner: Ahmet Talha Akyol.

Security rules from our Phase 2 analysis:
- in-memory only (":memory:"), nothing written to disk
- memory and thread limits
- enable_external_access = false: DuckDB cannot read files or the internet
- lock_configuration = true: the settings above cannot be changed later
- users never type raw SQL; only our own parameterised queries run
"""

import duckdb
import pandas as pd

from analytics import config


def create_connection(df: pd.DataFrame) -> duckdb.DuckDBPyConnection:
    """Create a locked-down DuckDB connection with the DataFrame as table `data`."""
    con = duckdb.connect(":memory:")
    con.execute(f"SET memory_limit = '{config.DUCKDB_MEMORY_LIMIT}'")
    con.execute(f"SET threads = {int(config.DUCKDB_THREADS)}")
    con.register(config.TABLE_NAME, df)
    con.execute("SET enable_external_access = false")
    con.execute("SET lock_configuration = true")
    return con


def basic_kpis(con: duckdb.DuckDBPyConnection) -> dict:
    """Row and column counts. TODO (Ahmet): sum/avg/min/max/median per numeric column."""
    rows = con.execute(f"SELECT COUNT(*) FROM {config.TABLE_NAME}").fetchone()[0]
    cols = len(con.execute(f"SELECT * FROM {config.TABLE_NAME} LIMIT 0").description)
    return {"rows": rows, "columns": cols}
