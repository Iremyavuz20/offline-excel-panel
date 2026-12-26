"""Local export of filtered data and reports. Owner: Muhammed Fatih Erayman.

Functions return bytes, so Streamlit's download button can save them
on the user's computer. Nothing is uploaded anywhere.
"""

import pandas as pd


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    """CSV with BOM so Excel opens Turkish characters correctly."""
    return df.to_csv(index=False).encode("utf-8-sig")


def to_excel_bytes(df: pd.DataFrame) -> bytes:
    """TODO (Muhammed Fatih): write df to an in-memory .xlsx file."""
    raise NotImplementedError


def summary_report_html(kpis: dict, anomalies: dict) -> str:
    """TODO (Muhammed Fatih): simple HTML summary report."""
    raise NotImplementedError
