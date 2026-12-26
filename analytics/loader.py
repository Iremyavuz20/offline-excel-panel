"""File reading and schema checks. Owner: Ahmet Talha Akyol.

Why pandas for Excel and not DuckDB's read_xlsx():
DuckDB's read_xlsx() needs the "excel" extension, which DuckDB downloads from
the internet the first time it is used. Without internet it fails, so it breaks
our offline goal. We read .xlsx with pandas + openpyxl (installed by pip, works
offline) and hand the DataFrame to DuckDB.
"""

import io
from pathlib import Path

import pandas as pd

from analytics import config


class FileValidationError(ValueError):
    """Raised when an uploaded file cannot be used. The message is shown to the user."""


def check_file(file_name: str, size_bytes: int) -> None:
    """Reject wrong file types and files that are too large."""
    ext = Path(file_name).suffix.lower()
    if ext not in config.ALLOWED_EXTENSIONS:
        raise FileValidationError(f"Unsupported file type '{ext}'. Please upload .xlsx or .csv.")
    if size_bytes > config.MAX_FILE_SIZE_MB * 1024 * 1024:
        raise FileValidationError(f"File is larger than {config.MAX_FILE_SIZE_MB} MB.")


def load_file(file_name: str, content: bytes) -> pd.DataFrame:
    """Read an uploaded .xlsx or .csv file into a DataFrame, fully in memory."""
    check_file(file_name, len(content))
    ext = Path(file_name).suffix.lower()
    buffer = io.BytesIO(content)
    try:
        if ext == ".xlsx":
            df = pd.read_excel(buffer, engine="openpyxl")
        else:
            # utf-8-sig also handles CSV files saved by Excel with a BOM.
            df = pd.read_csv(buffer, encoding="utf-8-sig")
    except Exception as exc:  # show a clear message instead of a crash
        raise FileValidationError(f"Could not read the file: {exc}") from exc

    if df.empty:
        raise FileValidationError("The file has no data rows.")
    return df


def validate_schema(df: pd.DataFrame) -> list[str]:
    """Return a list of warnings about the columns (empty list = no problems).

    TODO (Ahmet): detect text inside numeric columns, mixed types,
    unnamed columns, and Turkish date formats (Scenario C).
    """
    warnings = []
    unnamed = [c for c in df.columns if str(c).startswith("Unnamed")]
    if unnamed:
        warnings.append(f"{len(unnamed)} column(s) have no header name.")
    return warnings
