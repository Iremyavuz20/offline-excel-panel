"""File reading and schema checks. Owner: Ahmet Talha Akyol.

Why pandas for Excel and not DuckDB's read_xlsx():
DuckDB's read_xlsx() needs the "excel" extension, which DuckDB downloads from
the internet the first time it is used. Without internet it fails, so it breaks
our offline goal. We read .xlsx with pandas + openpyxl (installed by pip, works
offline) and hand the DataFrame to DuckDB.
"""

from __future__ import annotations

import csv
import datetime
import io
import re
from pathlib import Path

import pandas as pd

from analytics import config

# Matches standard or Turkish numeric strings, with optional currency symbols.
# Examples: "1234", "-45.67", "45,67", "1.234,56", "1,234.56", "1.250,00 TL", "₺500"
_NUMERIC_TEXT_RE = re.compile(
    r"^\s*[+-]?(?:₺|TL|TRY|\$|€)?\s*"
    r"(?:"
    r"\d{1,3}(?:\.\d{3})+,\d+"   # Turkish thousands + decimal comma: 1.234,56
    r"|\d{1,3}(?:,\d{3})+\.\d+"  # US thousands + decimal dot: 1,234.56
    r"|\d+[.,]\d+"               # Simple decimal: 45,67 or 45.67
    r"|\d+"                      # Integer: 1234
    r")"
    r"\s*(?:₺|TL|TRY|\$|€|%)?\s*$",
    re.IGNORECASE,
)

# Matches Turkish date formats: dd.mm.yyyy or dd/mm/yyyy (optional time).
_TR_DATE_RE = re.compile(
    r"^\s*(?:0?[1-9]|[12]\d|3[01])[./](?:0?[1-9]|1[0-2])[./](?:19|20)\d{2}"
    r"(?:\s+\d{1,2}:\d{2}(?::\d{2})?)?\s*$"
)


class FileValidationError(ValueError):
    """Raised when an uploaded file cannot be used. The message is shown to the user."""


def check_file(file_name: str, size_bytes: int) -> None:
    """Reject empty files, wrong file types, and files that are too large."""
    if not file_name or not str(file_name).strip():
        raise FileValidationError("File name is empty.")

    ext = Path(file_name).suffix.lower()
    if ext not in config.ALLOWED_EXTENSIONS:
        allowed = " or ".join(config.ALLOWED_EXTENSIONS)
        raise FileValidationError(f"Unsupported file type '{ext}'. Please upload {allowed}.")

    if size_bytes <= 0:
        raise FileValidationError("The uploaded file is empty (0 bytes).")

    max_bytes = config.MAX_FILE_SIZE_MB * 1024 * 1024
    if size_bytes > max_bytes:
        raise FileValidationError(f"File is larger than {config.MAX_FILE_SIZE_MB} MB.")


def _detect_csv_delimiter(sample_text: str) -> str:
    """Detect the CSV delimiter from a text sample (supports Turkish ';' exports)."""
    non_empty_lines = [line for line in sample_text.splitlines() if line.strip()][:20]
    if not non_empty_lines:
        return ","

    header = non_empty_lines[0]
    sample = "\n".join(non_empty_lines)
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters="".join(config.CSV_DELIMITERS))
        if dialect.delimiter in config.CSV_DELIMITERS:
            return dialect.delimiter
    except csv.Error:
        pass

    # Fallback: pick the delimiter that appears most frequently in the header line.
    counts = {sep: header.count(sep) for sep in config.CSV_DELIMITERS}
    best_sep = max(counts, key=counts.get)
    return best_sep if counts[best_sep] > 0 else ","


def _read_csv_bytes(content: bytes) -> pd.DataFrame:
    """Read CSV bytes trying UTF-8 (with BOM) first, then Turkish Windows encodings."""
    last_error: Exception | None = None
    for encoding in config.CSV_ENCODINGS:
        try:
            sample_text = content[:8192].decode(encoding, errors="strict")
        except UnicodeDecodeError as exc:
            last_error = exc
            continue

        sep = _detect_csv_delimiter(sample_text)
        try:
            return pd.read_csv(io.BytesIO(content), encoding=encoding, sep=sep)
        except UnicodeDecodeError as exc:
            last_error = exc
            continue
        except pd.errors.EmptyDataError as exc:
            raise FileValidationError("The CSV file has no readable columns or rows.") from exc
        except Exception as exc:
            raise FileValidationError(f"Could not read the CSV file: {exc}") from exc

    raise FileValidationError(
        f"Could not decode the CSV file with supported encodings ({', '.join(config.CSV_ENCODINGS)}): {last_error}"
    )


def _read_excel_bytes(content: bytes) -> pd.DataFrame:
    """Read an .xlsx file fully in memory using openpyxl (strictly offline)."""
    try:
        return pd.read_excel(io.BytesIO(content), engine="openpyxl")
    except Exception as exc:
        raise FileValidationError(f"Could not read the Excel file: {exc}") from exc


def load_file(file_name: str, content: bytes) -> pd.DataFrame:
    """Read an uploaded .xlsx or .csv file into a DataFrame, fully in memory."""
    check_file(file_name, len(content))
    ext = Path(file_name).suffix.lower()

    if ext == ".xlsx":
        df = _read_excel_bytes(content)
    else:
        df = _read_csv_bytes(content)

    if df.empty or len(df.columns) == 0:
        raise FileValidationError("The file has no data rows.")
    return df


def _type_bucket(value: object) -> str:
    """Classify a single non-null Python value into a coarse type bucket."""
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, (datetime.date, datetime.datetime, pd.Timestamp)):
        return "date"
    if isinstance(value, str):
        return "text"
    return type(value).__name__


def _is_numeric_text(value: object) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return True
    if isinstance(value, str):
        return bool(_NUMERIC_TEXT_RE.match(value))
    return False


def _is_turkish_date_text(value: object) -> bool:
    return isinstance(value, str) and bool(_TR_DATE_RE.match(value))


def _format_examples(values: list[object], limit: int = 3) -> str:
    seen: list[str] = []
    for v in values:
        text = repr(str(v).strip())
        if text not in seen:
            seen.append(text)
        if len(seen) >= limit:
            break
    return ", ".join(seen)


def validate_schema(df: pd.DataFrame) -> list[str]:
    """Return a list of warnings about the columns (empty list = no problems).

    Detects unnamed/duplicate/empty columns, mixed Python types, text inside
    numeric columns, and Turkish date formats stored as text (Scenario C).
    """
    warnings: list[str] = []

    # 1. Unnamed columns
    unnamed = [
        c for c in df.columns
        if str(c).strip() == "" or str(c).startswith("Unnamed:") or str(c) == "Unnamed"
    ]
    if unnamed:
        warnings.append(f"{len(unnamed)} column(s) have no header name.")

    # 2. Duplicate column names
    duplicated_mask = df.columns.duplicated(keep=False)
    if duplicated_mask.any():
        dup_names = sorted({str(c) for c in df.columns[duplicated_mask]})
        warnings.append(f"Duplicate column name(s) detected: {', '.join(dup_names)}.")

    # 3. Per-column content and type checks
    for idx in range(len(df.columns)):
        col_name = str(df.columns[idx])
        series = df.iloc[:, idx]
        non_null = series.dropna()

        if non_null.empty:
            warnings.append(f"Column '{col_name}' is completely empty (all values are missing).")
            continue

        # Already cleanly typed numeric, boolean, or datetime columns need no text checks
        if (
            pd.api.types.is_numeric_dtype(series)
            or pd.api.types.is_bool_dtype(series)
            or pd.api.types.is_datetime64_any_dtype(series)
        ):
            continue

        # Object / string column checks
        if pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series):
            values = non_null.tolist()
            total = len(values)

            # 3a. Mixed Python runtime types (common in malformed Excel cells)
            buckets = {_type_bucket(v) for v in values}
            if len(buckets) > 1:
                non_numeric = [v for v in values if not _is_numeric_text(v)]
                if "number" in buckets and "text" in buckets and non_numeric:
                    examples = _format_examples(non_numeric)
                    warnings.append(
                        f"Column '{col_name}' has mixed numeric and text values "
                        f"({len(non_numeric)} non-numeric row(s), e.g. {examples})."
                    )
                    continue
                bucket_list = ", ".join(sorted(buckets))
                warnings.append(
                    f"Column '{col_name}' has mixed data types ({bucket_list})."
                )
                continue

            # 3b. Turkish date strings stored as text (dd.mm.yyyy or dd/mm/yyyy)
            date_matches = sum(1 for v in values if _is_turkish_date_text(v))
            if date_matches / total >= config.DATE_TEXT_MIN_RATIO:
                bad_dates = [v for v in values if not _is_turkish_date_text(v)]
                if bad_dates:
                    examples = _format_examples(bad_dates)
                    warnings.append(
                        f"Column '{col_name}' looks like Turkish dates stored as text, "
                        f"with {len(bad_dates)} invalid value(s) (e.g. {examples})."
                    )
                else:
                    warnings.append(
                        f"Column '{col_name}' contains Turkish date strings stored as text "
                        f"(format dd.mm.yyyy / dd/mm/yyyy)."
                    )
                continue

            # 3c. Text inside numeric column, or numeric values stored as text (e.g. '45,50 TL')
            numeric_matches = sum(1 for v in values if _is_numeric_text(v))
            if numeric_matches / total >= config.NUMERIC_TEXT_MIN_RATIO:
                non_numeric = [v for v in values if not _is_numeric_text(v)]
                if non_numeric:
                    examples = _format_examples(non_numeric)
                    warnings.append(
                        f"Column '{col_name}' looks numeric but contains {len(non_numeric)} "
                        f"text value(s) (e.g. {examples})."
                    )
                else:
                    warnings.append(
                        f"Column '{col_name}' contains numeric values stored as text "
                        f"(e.g. comma decimals or currency symbols)."
                    )

    return warnings


def schema_preview(df: pd.DataFrame) -> pd.DataFrame:
    """Return a compact column-level schema summary DataFrame for UI preview."""
    total_rows = len(df)
    rows = []
    for idx in range(len(df.columns)):
        col_name = str(df.columns[idx])
        series = df.iloc[:, idx]
        null_count = int(series.isna().sum())
        rows.append(
            {
                "column": col_name,
                "dtype": str(series.dtype),
                "non_null": total_rows - null_count,
                "null_count": null_count,
            }
        )
    return pd.DataFrame(rows, columns=["column", "dtype", "non_null", "null_count"])
