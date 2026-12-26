"""Page layout and KPI cards. Owner: Pelin Savaş."""

import streamlit as st


def page_header() -> None:
    st.title("Offline Excel & CSV Analytics Panel")
    st.caption("All processing runs on this computer. No data leaves your device.")


def kpi_cards(kpis: dict) -> None:
    """TODO (Pelin): more KPI cards (sums, averages, missing values)."""
    col1, col2 = st.columns(2)
    col1.metric("Rows", f"{kpis['rows']:,}")
    col2.metric("Columns", kpis["columns"])
