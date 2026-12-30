"""Shared settings. Owner: Ahmet Talha Akyol.

Change values here, not inside other modules, so everyone uses the same limits.
"""

# DuckDB resource limits (target: CPU-only laptops with 8-16 GB RAM)
DUCKDB_MEMORY_LIMIT = "2GB"
DUCKDB_THREADS = 2

# Upload limits
MAX_FILE_SIZE_MB = 200
ALLOWED_EXTENSIONS = (".xlsx", ".csv")

# CSV parsing fallbacks (UTF-8 with BOM first, then Windows Turkish encoding)
CSV_ENCODINGS = ("utf-8-sig", "utf-8", "cp1254", "latin1")
CSV_DELIMITERS = (",", ";", "\t", "|")

# Schema validation thresholds
NUMERIC_TEXT_MIN_RATIO = 0.5
DATE_TEXT_MIN_RATIO = 0.5

# Name of the table every module queries
TABLE_NAME = "data"
