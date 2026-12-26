"""Shared settings. Owner: Ahmet Talha Akyol.

Change values here, not inside other modules, so everyone uses the same limits.
"""

# DuckDB resource limits (target: CPU-only laptops with 8-16 GB RAM)
DUCKDB_MEMORY_LIMIT = "2GB"
DUCKDB_THREADS = 2

# Upload limits
MAX_FILE_SIZE_MB = 200
ALLOWED_EXTENSIONS = (".xlsx", ".csv")

# Name of the table every module queries
TABLE_NAME = "data"
