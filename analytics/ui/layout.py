"""Page layout and KPI cards. Owner: Pelin Savaş."""

import streamlit as st


def page_header() -> None:
    st.title("Offline Excel & CSV Analytics Panel")
    st.caption("All processing runs on this computer. No data leaves your device.")


def kpi_cards(kpis: dict) -> None:
    """Display summary KPI cards (rows, columns, missing values, sums, averages)."""
    col1, col2, col3, col4 = st.columns(4)

    rows = kpis.get("rows", 0)
    cols = kpis.get("columns", 0)
    col1.metric("Rows", f"{rows:,}" if isinstance(rows, (int, float)) else str(rows))
    col2.metric("Columns", cols)

    # Missing values (eksik değerler)
    missing = kpis.get("missing_values", kpis.get("missing", None))
    if missing is not None:
        if isinstance(missing, (int, float)):
            col3.metric("Missing Values", f"{missing:,}")
        else:
            col3.metric("Missing Values", str(missing))
    else:
        col3.metric("Missing Values", "N/A")

    # Duplicate rows (opsiyonel gelirse)
    duplicates = kpis.get("duplicates", kpis.get("duplicate_rows", None))
    if duplicates is not None:
        col4.metric("Duplicates", f"{duplicates:,}" if isinstance(duplicates, (int, float)) else str(duplicates))
    else:
        col4.metric("Status", "Offline / Local")

    # Sums & Averages (toplamlar ve ortalamalar)
    sums = kpis.get("sums", None)
    averages = kpis.get("averages", kpis.get("means", None))

    if sums or averages:
        st.subheader("Numeric Summary")
        s_col, a_col = st.columns(2)

        with s_col:
            st.markdown("**Sums**")
            if isinstance(sums, dict):
                for name, val in sums.items():
                    formatted = f"{val:,.2f}" if isinstance(val, (int, float)) else str(val)
                    st.metric(str(name), formatted)
            elif sums is not None:
                st.metric("Total Sum", f"{sums:,.2f}" if isinstance(sums, (int, float)) else str(sums))

        with a_col:
            st.markdown("**Averages**")
            if isinstance(averages, dict):
                for name, val in averages.items():
                    formatted = f"{val:,.2f}" if isinstance(val, (int, float)) else str(val)
                    st.metric(str(name), formatted)
            elif averages is not None:
                st.metric("Average", f"{averages:,.2f}" if isinstance(averages, (int, float)) else str(averages))
